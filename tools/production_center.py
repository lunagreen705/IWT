"""Single offline entry point for IWT first-part production tools."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys
import webbrowser

ROOT = Path(__file__).resolve().parents[1]

PAGES = {
    "home": "editor/production.html",
    "duo_story": "writing/drafts/part2-16-30/IWT-A_Reading-01-30.html",
    "duo_manual": "tools/duet/README.md",
    "author": "editor/part1-author.html",
    "cues": "editor/part1-cues.html",
    "advanced": "editor/workspace.html",
    "vfx": "editor/vfx.html",
    "review": "art/source-preview.html",
    "manual": "docs/offline-production.md",
}
PROGRAMS = {
    "duo_offline": ["tools/duet/offline.py"],
    "intake": ["tools/asset_intake_gui.py"],
    "adopt": ["tools/asset_adoption.py", "gui"],
    "build": ["tools/part1_offline.py"],
    "quality": ["tools/part1_quality.py", "--run", "--open"],
    "backup": ["tools/project_backup.py", "gui"],
}
LABELS = (
    ("duo_story", "DUO30｜兩部互動審讀", "現行三十章內容的離線閱讀"),
    ("duo_offline", "DUO30｜檢查及私人試玩", "靜態檢查、隔離 Lint、私人試玩"),
    ("duo_manual", "DUO30｜操作手冊", "現行三十章技術與私人建置"),
    ("author", "歷史｜十三章劇本工作台", "舊稿寫作、另存；非現行 DUO30"),
    ("intake", "B 組｜素材交件", "驗證新交件、建立候選匯入計畫"),
    ("adopt", "02b｜總監核准媒體", "明確選定素材才能進入引擎"),
    ("cues", "歷史｜十三章演出對接", "僅在獨立歷史副本套用映射"),
    ("build", "歷史｜十三章私人試玩", "只適用獨立歷史副本，不發布"),
    ("quality", "歷史｜十三章品質與缺件", "舊版報告，不代表 DUO30"),
    ("backup", "備份與還原", "驗證快照；還原到全新目錄"),
    ("advanced", "進階編輯器", "角色、分鏡、劇情分支與條件"),
    ("vfx", "程式特效試看", "使用既有程式化效果"),
    ("review", "原件視聽審查", "打開現有素材，不改核准狀態"),
    ("manual", "操作手冊", "離線維護與故障排除"),
)


def path_for(action: str, root: Path = ROOT) -> Path:
    if action in PAGES:
        relative = PAGES[action]
    elif action in PROGRAMS:
        relative = PROGRAMS[action][0]
    else:
        raise ValueError(f"未知工具：{action}")
    path = root / relative
    if not path.is_file():
        raise FileNotFoundError(f"找不到 {relative}，請先解壓完整 IWT 專案。")
    return path


def launch(action: str, root: Path = ROOT):
    path = path_for(action, root)
    if action in PAGES:
        if not webbrowser.open(path.resolve().as_uri()):
            print("請手動開啟：" + str(path))
        return None
    # Fixed program/arguments only. User input never becomes shell code.
    return subprocess.Popen([sys.executable, str(path), *PROGRAMS[action][1:]], cwd=root)


def apply_cues(mapping: Path, root: Path = ROOT) -> str:
    """Explicitly apply a user-selected data file, never execute its contents."""
    from build_part1 import require_legacy
    require_legacy(root)
    mapping = Path(mapping).resolve()
    if not mapping.is_file() or mapping.suffix.lower() != ".json":
        raise ValueError("請選擇從演出對接工作台匯出的 JSON。")
    steps = [
        ["tools/build_part1_bindings.py", "--mapping", str(mapping)],
        ["tools/build_part1.py", "--apply-bindings", str(mapping)],
        ["tools/build_part1.py", "--check"],
    ]
    output = []
    for argv in steps:
        result = subprocess.run([sys.executable, str(root / argv[0]), *argv[1:]],
                                cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                encoding="utf-8", errors="replace", timeout=60)
        output.append(result.stdout)
        if result.returncode:
            raise ValueError(f"演出驗證或套用未通過：\n{result.stdout[-2500:]}")
    return "\n".join(output)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--open", choices=[*PAGES, *PROGRAMS])
    mode.add_argument("--check", action="store_true", help="只確認入口檔案，不啟動")
    mode.add_argument("--apply-cue-json", type=Path, help="明確選擇要驗證並套用的演出 JSON")
    args = parser.parse_args(argv)
    if args.apply_cue_json:
        try:
            print(apply_cues(args.apply_cue_json))
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            parser.error(str(exc))
        return 0
    if args.check:
        failures = []
        for action in [*PAGES, *PROGRAMS]:
            try:
                print(f"OK {action}: {path_for(action).relative_to(ROOT)}")
            except FileNotFoundError as exc:
                failures.append(str(exc))
        for failure in failures:
            print(failure, file=sys.stderr)
        return int(bool(failures))
    if args.open:
        try:
            launch(args.open)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        return 0
    try:
        import tkinter as tk
        from tkinter import ttk, messagebox, filedialog
        window = tk.Tk()
    except Exception as exc:
        # A missing Tk display should never block the browser-only editors.
        print(f"桌面選單不可用，改開瀏覽器製作中心：{exc}", file=sys.stderr)
        launch("home")
        return 0
    window.title("IWT｜離線製作中心")
    window.geometry("860x780")
    window.minsize(650, 500)
    panel = ttk.Frame(window, padding=16)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="IWT · 離線製作中心", font=("TkDefaultFont", 18, "bold")).pack(anchor="w")
    ttk.Label(panel, text="原作與素材由總監核准。工具只在本機運作，不自動發布。").pack(anchor="w", pady=(4, 12))
    grid = ttk.Frame(panel)
    grid.pack(fill="both", expand=True)
    for col in (0, 1):
        grid.columnconfigure(col, weight=1, uniform="buttons")
    children = {}
    status = tk.StringVar(value="就緒")

    def start(action):
        child = children.get(action)
        if child is not None and child.poll() is None:
            status.set("這個工具已經開啟。")
            return
        try:
            child = launch(action)
            if child is not None:
                children[action] = child
                status.set("已啟動；請依工具視窗提示操作。")
            else:
                status.set("已要求瀏覽器開啟。")
        except (OSError, ValueError) as exc:
            messagebox.showerror("無法開啟", str(exc))

    for index, (action, title, subtitle) in enumerate(LABELS):
        card = ttk.Frame(grid, padding=5)
        card.grid(row=index//2, column=index%2, sticky="nsew", padx=3, pady=4)
        ttk.Button(card, text=title, command=lambda key=action: start(key)).pack(fill="x")
        ttk.Label(card, text=subtitle, wraplength=300).pack(anchor="w")
    def choose_cues():
        selected = filedialog.askopenfilename(title="選擇演出 JSON", filetypes=[("演出 JSON", "*.json")])
        if not selected:
            return
        if not messagebox.askyesno("套用核准演出", "這會更新獨立歷史十三章副本的演出映射及生成稿，不改作者原稿或美術。要繼續嗎？"):
            return
        try:
            result = apply_cues(Path(selected))
            status.set("演出已套用且生成稿核對通過。")
            messagebox.showinfo("套用完成", result[-1200:] or "驗證通過。")
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            messagebox.showerror("無法套用", str(exc))
    from build_part1 import is_duo30
    cue_button = ttk.Button(panel, text="十三章歷史演出 JSON（只能獨立副本）", command=choose_cues)
    cue_button.pack(fill="x", pady=(6, 2))
    if is_duo30(ROOT):
        cue_button.state(["disabled"])
        ttk.Label(panel, text="DUO30 正式工程：已封鎖舊十三章的覆寫操作。", wraplength=650).pack(anchor="w")
    ttk.Separator(panel).pack(fill="x", pady=6)
    ttk.Label(panel, textvariable=status).pack(anchor="w")
    ttk.Button(panel, text="瀏覽器版製作中心", command=lambda: start("home")).pack(anchor="e")

    def poll():
        ended = [(key, child.poll()) for key, child in children.items() if child.poll() is not None]
        for key, code in ended:
            del children[key]
            status.set("工具正常結束。" if code == 0 else f"{key} 工具結束碼 {code}，請查看工具的錯誤或報告。")
        window.after(500, poll)
    poll()
    window.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
