"""Offline DUO30 validation, isolated preview and local-only package."""
import argparse
from datetime import datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from build import ROOT, build
from local_launcher import discover_sdk
from test_engine import MODULES, resources
from rebuild import rebuild

HERE = Path(__file__).resolve().parent


def output_path(raw):
    out = Path(raw).expanduser().resolve()
    if out.exists() or out.is_relative_to(ROOT) or ROOT.is_relative_to(out) or not out.parent.is_dir():
        raise ValueError("輸出必須是倉庫外、上層存在、尚不存在的新資料夾")
    return out


def hash_file(path):
    digest = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def preview_signature(project):
    """Check the exact source checkout and the same local compiled statements."""
    game = project / "game"
    if project.is_symlink() or game.is_symlink() or not game.is_dir():
        raise ValueError("私人試玩資料夾不完整")
    if any(p.is_symlink() for p in project.rglob("*")):
        raise ValueError("私人試玩含有符號連結，請使用原始獨立副本")
    expected = resources() | {"game/" + name + ".rpy" for name in MODULES}
    expected.update(p.relative_to(ROOT).as_posix() for p in (ROOT / "game/duet").rglob("*") if p.is_file())
    compiled = {"game/" + name + ".rpyc" for name in MODULES}
    actual = {p.relative_to(project).as_posix() for p in game.rglob("*") if p.is_file()}
    def engine_data(rel):
        path = Path(rel)
        # Ren'Py also maintains a game-local save location, even with a
        # separate RENPY_PATH_TO_SAVES. Keep that private copy intact.
        if path.parent.as_posix() == "game/saves":
            return path.name == "persistent" or path.suffix == ".save"
        if rel in {"game/cache/bytecode-312.rpyb", "game/cache/py3analysis.rpyb", "game/cache/screens.rpyb"}:
            return True
        return (rel == "game/script_version.txt" or
                (rel.startswith("game/cache/") and path.suffix.lower() not in
                 (".rpy", ".rpyc", ".rpym", ".rpymc", ".rpyb", ".py", ".pyc", ".rpa", ".ren.py")))
    unexpected = {p for p in actual - expected - compiled if not engine_data(p)}
    missing = (expected | compiled) - actual
    if unexpected or missing:
        raise ValueError("私人試玩檔案不完整或含有額外檔案；不執行\n"
                         + "缺少：" + ", ".join(sorted(missing)) + "\n"
                         + "額外：" + ", ".join(sorted(unexpected)))
    sources = {}
    for rel in sorted(expected):
        source = hash_file(ROOT / rel)
        if hash_file(project / rel) != source:
            raise ValueError("私人試玩與本版來源不同：" + rel)
        sources[rel] = source
    return {"format": 1, "sources": sources,
            "compiled": {rel: hash_file(project / rel) for rel in sorted(compiled)}}


def write_preview(out, project):
    signature = preview_signature(project)
    marker = out / "preview.json"
    if marker.is_symlink():
        raise ValueError("私人試玩識別檔不可為符號連結")
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=out,
                                     prefix=".preview-", delete=False) as stream:
        temp = Path(stream.name)
        json.dump(signature, stream, sort_keys=True)
    try:
        os.replace(temp, marker)
    finally:
        if temp.exists():
            temp.unlink()


def resume_path(raw):
    out = Path(raw).expanduser().resolve()
    if not out.is_dir() or out.is_relative_to(ROOT) or ROOT.is_relative_to(out):
        raise ValueError("請選擇倉庫外既有的私人試玩輸出資料夾")
    marker = out / "preview.json"
    saves = out / "preview-saves"
    log = out / "offline.log"
    if any(p.is_symlink() for p in (marker, saves, log)) or not marker.is_file() or not saves.is_dir() or not log.is_file():
        raise ValueError("不支援此資料夾：找不到同版私人試玩識別、存檔或報告")
    if any(p.is_symlink() for p in saves.rglob("*")):
        raise ValueError("私人存檔含符號連結，不讀寫")
    if json.loads(marker.read_text(encoding="utf-8")) != preview_signature(out / "IWT"):
        raise ValueError("試玩程式版本或已編譯語句已改變；請保留原存檔，不強行讀取")
    return out


def run(mode, output=None, sdk_path=None, baseline=None):
    if mode not in ("check", "stage", "lint", "play", "resume", "build"):
        raise ValueError("未知模式")
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    command = [sys.executable, str(HERE / "check.py")]
    if mode == "check":
        subprocess.run(command, cwd=ROOT, env=env, check=True)
        return
    if not output:
        raise ValueError("請指定 --output")
    out = resume_path(output) if mode == "resume" else output_path(output)
    if mode in ("lint", "play", "resume", "build"):
        sdk = discover_sdk(ROOT, explicit=sdk_path)
        if not sdk:
            raise ValueError("請指定已安裝 Ren’Py 8.6.2 SDK 根目錄；不會下載")
        exe = sdk / ("renpy.exe" if os.name == "nt" else "renpy.sh")
    if mode == "build":
        if not baseline or not Path(baseline).is_file():
            raise ValueError("建包須提供 0.11-DUO30 或 0.12.1-DUO30 原版 ZIP（--baseline），以維持語句 ID")
        baseline = Path(baseline).resolve()
    if mode != "resume":
        out.mkdir()
        (out / "preview-saves").mkdir()
    project = out / "IWT"
    env["RENPY_PATH_TO_SAVES"] = str(out / "preview-saves")
    # Refuse concurrent launches of the same private save root.
    lock = out / "preview.lock"
    try:
        with lock.open("x"):
            pass
    except FileExistsError as exc:
        raise ValueError("私人試玩仍在執行，或前次中斷留有 preview.lock；請先確認遊戲已關閉。") from exc
    try:
        execute(mode, out, project, env, command, exe if mode in ("lint","play","resume","build") else None,
                sdk if mode in ("lint","play","resume","build") else None, baseline)
    finally:
        lock.unlink()
    print("完成（只在本機）：", out)
    if mode == "build":
        print("私人包；尚未做跨版本存檔／真人／另一平台驗收，不是正式發行。")


def execute(mode, out, project, env, command, exe, sdk, baseline):
    with (out / "offline.log").open("a" if mode == "resume" else "x", encoding="utf-8") as log:
        def step(*args, cwd=ROOT):
            print("RUN", *map(str, args), file=log, flush=True)
            subprocess.run([str(a) for a in args], cwd=cwd, env=env, stdout=log,
                           stderr=subprocess.STDOUT, check=True)
        step(*command)
        if mode == "resume":
            # Re-check after acquiring the lock; never regenerate .rpyc.
            resume_path(out)
            step(exe, project, cwd=out)
            write_preview(out, project)
            return
        if mode == "build":
            rebuild(ROOT / "game/duet", project, baseline)
        else:
            build(ROOT / "game/duet", project)
        if mode in ("lint", "play", "build"):
            step(exe, project, "lint", "--error-code", cwd=out)
        if mode in ("lint", "play"):
            write_preview(out, project)
        if mode == "play":
            step(exe, project, cwd=out)
            write_preview(out, project)
        if mode == "build":
            dist = out / "dist"
            step(exe, sdk / "launcher", "distribute", project, "--package", "pc", "--no-update", "--destination", dist, cwd=out)
            archives = list(dist.glob("*-pc.zip"))
            if len(archives) != 1:
                raise ValueError("沒有唯一 PC ZIP，不交付")
            step(*command, project, archives[0])



def gui():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
    window = tk.Tk()
    window.title("IWT｜DUO30 正篇離線工具")
    window.geometry("760x340")
    window.minsize(560, 280)
    pane = ttk.Frame(window, padding=14)
    pane.pack(fill="both", expand=True)
    pane.columnconfigure(1, weight=1)
    def name():
        return "IWT-DUO30-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    dest = tk.StringVar(value=str(ROOT.parent / name()))
    sdk = tk.StringVar(value=str(discover_sdk(ROOT) or ""))
    status = tk.StringVar(value="靜態檢查不需 SDK。私人試玩可再開原輸出資料夾續讀，不碰正式存檔。")
    def pick_sdk():
        d = filedialog.askdirectory(title="選擇 Ren’Py 8.6.2 SDK 根目錄")
        if d:
            sdk.set(d)
    def pick_dest():
        d = filedialog.askdirectory(title="選擇輸出資料夾的上層目錄（自動建立新資料夾）")
        if d:
            dest.set(str(Path(d) / name()))
    for row, label, var, pick in ((0, "SDK", sdk, pick_sdk), (1, "輸出", dest, pick_dest)):
        ttk.Label(pane, text=label).grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(pane, textvariable=var).grid(row=row, column=1, sticky="ew", padx=5)
        ttk.Button(pane, text="選擇", command=pick).grid(row=row, column=2)
    buttons = ttk.Frame(pane)
    buttons.grid(row=2, column=0, columnspan=3, pady=14)
    widgets = []
    active = None
    def launch(mode):
        nonlocal active
        if active is not None:
            return
        cmd = [sys.executable, str(Path(__file__).resolve()), mode]
        selected = dest.get()
        if mode == "resume":
            selected = filedialog.askdirectory(title="選擇原私人試玩輸出資料夾（含 preview.json）")
            if not selected:
                return
        if mode != "check":
            cmd += ["--output", selected]
            if sdk.get():
                cmd += ["--sdk", sdk.get()]
        stream = tempfile.TemporaryFile()
        try:
            active = subprocess.Popen(cmd, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                      env=dict(os.environ, PYTHONUTF8="1"))
        except OSError as exc:
            stream.close()
            messagebox.showerror("無法啟動", str(exc))
            return
        for b in widgets:
            b.configure(state="disabled")
        status.set("正在執行／私人遊戲開啟中…")
        def poll():
            nonlocal active
            rc = active.poll()
            if rc is None:
                window.after(300, poll)
                return
            stream.seek(0)
            msg = stream.read().decode("utf-8", "replace")[-1800:]
            stream.close()
            active = None
            for b in widgets:
                b.configure(state="normal")
            status.set("完成" if rc == 0 else "失敗；若有輸出，請查看 offline.log")
            (messagebox.showinfo if rc == 0 else messagebox.showerror)("結果", msg or status.get())
            if mode != "check" and dest.get() == selected and Path(selected).exists():
                dest.set(str(Path(selected).parent / name()))
        window.after(300, poll)
    for mode, label in (("check", "靜態檢查"), ("lint", "隔離 Lint"), ("play", "私人試玩"), ("resume", "繼續私人試玩")):
        b = ttk.Button(buttons, text=label, command=lambda m=mode: launch(m))
        b.pack(side="left", padx=4)
        widgets.append(b)
    ttk.Label(pane, textvariable=status, wraplength=620).grid(row=3, column=0, columnspan=3, sticky="w")
    ttk.Label(pane, text="歷史十三章不在此工具；不讀寫正式存檔。", wraplength=620).grid(row=4, column=0, columnspan=3, sticky="w")
    def close():
        if active is not None:
            messagebox.showinfo("執行中", "請先關閉私人遊戲或等檢查結束。")
        else:
            window.destroy()
    window.protocol("WM_DELETE_WINDOW", close)
    window.mainloop()
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", default="gui", choices=("gui", "check", "stage", "lint", "play", "resume", "build"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--sdk", type=Path)
    parser.add_argument("--baseline", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.mode == "gui":
            return gui()
        run(args.mode, args.output, args.sdk, args.baseline)
    except (OSError, ValueError, AssertionError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"失敗：{exc}；若已有輸出，請查看 offline.log。\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
