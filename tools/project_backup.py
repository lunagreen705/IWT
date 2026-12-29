"""IWT project snapshot and recovery. Standard library only; never executes archive files."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import shutil
import stat
import sys
import unicodedata
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "IWT-BACKUP-MANIFEST.json"
FORMAT = "iwt-project-backup-v1"
MAX_FILES = 25_000
MAX_FILE = 4 * 1024**3
MAX_TOTAL = 32 * 1024**3
MAX_MANIFEST = 16 * 1024**2
CHUNK = 1024**2
ROOT_FILES = {".gitattributes", ".gitignore", "AGENTS.md", "HANDOFF.md", "README.md"}
EXTENSIONS = {
    ".github": {".yml", ".yaml", ".md"},
    "art": {".md", ".png", ".json", ".wav", ".ogg", ".svg", ".psd", ".cjs", ".txt", ".js", ".py", ".html", ".jpg", ".jpeg", ".webp", ".mp4"},
    "docs": {".md", ".csv", ".json", ".tsv", ".txt"},
    "editor": {".md", ".js", ".cjs", ".css", ".html", ".json", ".svg", ".png", ".txt"},
    "game": {".rpy", ".py", ".png", ".webp", ".jpg", ".jpeg", ".ogg", ".wav", ".mp4", ".txt", ".otf", ".ttf", ".json", ".svg"},
    "tools": {".json", ".py", ".rpy", ".cjs", ".js", ".txt", ".md", ".html", ".css"},
    "vendor": {".part0", ".part1", ".md", ".sha256", ".txt"},
    "web": {".html", ".js", ".css", ".svg", ".png", ".json", ".md", ".txt"},
    "writing": {".md", ".txt", ".json", ".docx", ".html", ".csv", ".tsv"},
}
MEDIA_EXT = {".png", ".webp", ".jpg", ".jpeg", ".ogg", ".wav", ".mp4", ".svg", ".psd"}
DENIED_DIRS = {"cache", "saves", "save", "private", "secrets", "credentials", "node_modules", "__pycache__", "dist", "build", "local", "tmp", "temp", "backups", "releases", "venv", "sdk", "renpy-sdk"}
DENIED_NAMES = {"persistent", "bytecode.rpyb", "thumbs.db", "traceback.txt", "errors.txt", "log.txt", "lint.txt", "desktop.ini", "id_rsa", "id_ed25519"}
SENSITIVE_NAME = re.compile(r"(?:^|[-_.])(?:credentials?|passwords?|secrets?|access[-_]?tokens?|api[-_]?keys?|private[-_]?keys?)(?:$|[-_.])", re.I)
REQUIRED = {"README.md", "AGENTS.md", "HANDOFF.md", "docs/assets.csv", "game/script.rpy", "game/catalog.rpy", "writing/part1-source.json"}
WINDOWS_DEVICE = re.compile(r"^(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])$", re.I)


def relative_path(value: str) -> str:
    """A portable file name, not an absolute or alias path on POSIX or Windows."""
    if not isinstance(value, str) or not value or len(value) > 1024 or "\\" in value:
        raise ValueError(f"不安全路徑：{value!r}")
    if unicodedata.normalize("NFC", value) != value or any(ord(c) < 32 or ord(c) == 127 or c in '<>:"|?*' for c in value):
        raise ValueError(f"不安全路徑：{value!r}")
    for part in value.split("/"):
        if not part or part in (".", "..") or part.endswith((".", " ")) or WINDOWS_DEVICE.fullmatch(part.split(".", 1)[0]) or len(part) > 255:
            raise ValueError(f"不安全路徑：{value!r}")
    return value


def permitted(path: str) -> bool:
    relative_path(path)
    parts = path.split("/")
    if path in ROOT_FILES:
        return True
    if len(parts) == 1:
        return bool(re.fullmatch(r"IWT-[A-Za-z0-9_-]+\.(?:cmd|sh)", path))
    if parts[0] not in EXTENSIONS:
        return False
    if any(p.startswith(".") for p in parts[1:]):
        return False
    if any(p.casefold() in DENIED_DIRS or SENSITIVE_NAME.search(p) for p in parts[1:-1]):
        return False
    name = parts[-1].casefold()
    if name in DENIED_NAMES or name.startswith("screenshot") or SENSITIVE_NAME.search(name):
        return False
    return PurePosixPath(path).suffix.lower() in EXTENSIONS[parts[0]]


def alias_check(paths):
    """Reject both file/file case aliases and case aliases of shared directories."""
    seen = {}
    exact = set()
    for path in paths:
        relative_path(path)
        if path in exact:
            raise ValueError(f"重複名稱：{path}")
        exact.add(path)
        parts = path.split("/")
        for j in range(1, len(parts) + 1):
            prefix = "/".join(parts[:j])
            key = prefix.casefold()
            if key in seen and seen[key] != prefix:
                raise ValueError(f"同名大小寫碰撞：{prefix} / {seen[key]}")
            seen[key] = prefix
    for path in exact:
        parts = path.split("/")
        if any("/".join(parts[:j]) in exact for j in range(1, len(parts))):
            raise ValueError(f"檔案和資料夾碰撞：{path}")


def plain(path: Path):
    # Also reject junctions/reparse objects on Windows, and special files/hard links.
    st = path.lstat()
    if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400:
        raise ValueError(f"禁止連結或重解析點：{path}")
    return st


def verified_file(root: Path, rel: str):
    p = root
    relative_path(rel)
    for part in rel.split("/"):
        p /= part
        st = plain(p)
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise ValueError(f"不是單一普通檔案：{rel}")
    return p


def load_register(data: bytes):
    approved, listed, seen_ids = set(), set(), set()
    rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
    if not {"id", "審核", "使用", "路徑"} <= set(rows.fieldnames or []):
        raise ValueError("assets.csv 格式不正確")
    for row in rows:
        key, rel = row["id"], row["路徑"]
        if not key or key in seen_ids or rel is None:
            raise ValueError("assets.csv 素材 ID 重複或欄位缺失")
        seen_ids.add(key)
        if rel:
            if not permitted(rel):
                raise ValueError(f"素材登記路徑不在備份範圍：{rel}")
            listed.add(rel)
        if row["使用"] == "引擎":
            if row["審核"] != "已完成" or not rel.startswith(("game/art/", "game/audio/")) or rel.startswith("game/art/backdrops/") or PurePosixPath(rel).suffix not in {".png", ".webp", ".ogg"}:
                raise ValueError(f"引擎素材不符合核准路徑：{key}")
            approved.add(rel)
    if not approved:
        raise ValueError("assets.csv 未有已登記的引擎素材")
    return approved, listed


def included(rel, mode, approved):
    if mode == "full":
        return True
    suffix = PurePosixPath(rel).suffix.lower()
    if rel.startswith(("game/art/", "game/audio/")):
        return rel in approved
    # Keep manuscript/code/metadata and fonts; non-engine media stays full-only.
    return suffix not in MEDIA_EXT


def walk_error(exc):
    raise exc


def inventory(source: Path, mode: str):
    source = Path(source).resolve()
    if mode not in ("full", "lean"):
        raise ValueError("未知備份模式")
    for rel in REQUIRED:
        try:
            verified_file(source, rel)
        except FileNotFoundError as exc:
            raise ValueError(f"不是完整 IWT 工作目錄（找不到 {rel}）") from exc
    approved, listed = load_register(verified_file(source, "docs/assets.csv").read_bytes())
    paths, omitted = [], []
    for path in source.iterdir():
        name = path.name
        if name not in EXTENSIONS and name not in ROOT_FILES and not re.fullmatch(r"IWT-[A-Za-z0-9_-]+\.(?:cmd|sh)", name):
            # Not authorized project content: do not descend or read.
            omitted.append(name)
            continue
        st = plain(path)
        if stat.S_ISREG(st.st_mode) and permitted(name):
            paths.append(name)
            continue
        if name not in EXTENSIONS or not stat.S_ISDIR(st.st_mode):
            raise ValueError(f"預期專案資料夾：{name}")
        for folder, dirs, files in os.walk(path, followlinks=False, onerror=walk_error):
            folder = Path(folder)
            for d in dirs[:]:
                if d.startswith(".") or d.casefold() in DENIED_DIRS or SENSITIVE_NAME.search(d):
                    dirs.remove(d)
                    omitted.append((folder / d).relative_to(source).as_posix() + "/")
                    continue
                plain(folder / d)
            for file in files:
                rel = (folder / file).relative_to(source).as_posix()
                # Existing cache/private files are excluded without opening.
                try:
                    allowed = permitted(rel)
                except ValueError:
                    raise ValueError(f"專案內不安全的名稱：{rel}") from None
                if not allowed or not included(rel, mode, approved):
                    omitted.append(rel)
                    continue
                verified_file(source, rel)
                paths.append(rel)
    alias_check(paths)
    selected = set(paths)
    need = REQUIRED | (listed if mode == "full" else approved)
    if need - selected:
        raise ValueError(f"缺少登記檔案：{', '.join(sorted(need - selected)[:12])}")
    sizes = {p: verified_file(source, p).stat().st_size for p in paths}
    if len(paths) > MAX_FILES or max(sizes.values(), default=0) > MAX_FILE or sum(sizes.values()) > MAX_TOTAL:
        raise ValueError("超過安全備份上限：請將大型原件另存")
    return sorted(paths), sorted(omitted), sizes


def scan(source, mode="full"):
    paths, omitted, sizes = inventory(source, mode)
    return {"kind": FORMAT, "mode": mode, "file_count": len(paths), "bytes": sum(sizes.values()), "omitted_count": len(omitted), "omitted": omitted, "network": False}


def new_target(path, source=None):
    path = Path(path).expanduser().absolute()
    # Resolve only the existing parent; never follow a leaf symlink.
    parent = path.parent.resolve(strict=True)
    dest = parent / path.name
    if dest.exists() or dest.is_symlink():
        raise ValueError(f"不覆寫既有檔案或資料夾：{dest}")
    if not parent.is_dir():
        raise ValueError("目的地上層必須是已存在的資料夾")
    if source and dest.is_relative_to(Path(source).resolve()):
        raise ValueError("備份須放在專案資料夾之外")
    return dest


def stream_digest(inp, out=None, limit=MAX_FILE):
    digest = hashlib.sha256()
    size = 0
    while chunk := inp.read(CHUNK):
        size += len(chunk)
        if size > limit:
            raise ValueError("資料超過宣告長度")
        digest.update(chunk)
        if out is not None:
            out.write(chunk)
    return size, digest.hexdigest()


def snapshot(source, archive, mode="full", progress=None):
    source = Path(source).resolve()
    archive = new_target(archive, source)
    paths, omitted, sizes = inventory(source, mode)
    owned = False
    rows = []
    try:
        fd = os.open(archive, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
        owned = True
        with os.fdopen(fd, "wb") as raw:
            with zipfile.ZipFile(raw, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=3, allowZip64=True) as z:
                for i, rel in enumerate(paths, 1):
                    if progress:
                        progress(f"{i}/{len(paths)} {rel}")
                    p = verified_file(source, rel)
                    before = p.stat()
                    info = zipfile.ZipInfo(rel)
                    info.compress_type = zipfile.ZIP_DEFLATED
                    info.external_attr = (stat.S_IFREG | 0o644) << 16
                    info.create_system = 3
                    with p.open("rb") as inp, z.open(info, "w", force_zip64=True) as out:
                        n, digest = stream_digest(inp, out)
                    after = p.stat()
                    if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino) or n != sizes[rel]:
                        raise ValueError(f"備份中檔案被更改：{rel}，請先停止編輯再重試")
                    rows.append({"path": rel, "bytes": n, "sha256": digest})
                # Prevent a silently inconsistent snapshot if a different file changes during copy.
                for row in rows:
                    with verified_file(source, row["path"]).open("rb") as f:
                        if stream_digest(f) != (row["bytes"], row["sha256"]):
                            raise ValueError(f"備份中檔案有變動：{row['path']}")
                final_paths, _, _ = inventory(source, mode)
                if final_paths != paths:
                    raise ValueError("備份中專案檔案規模改變")
                manifest = {"kind": FORMAT, "mode": mode, "created_utc": datetime.now(timezone.utc).isoformat(), "files": rows}
                z.writestr(MANIFEST, json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
            raw.flush()
            os.fsync(raw.fileno())
        result = verify(archive)
    except BaseException:
        if owned:
            archive.unlink(missing_ok=True)
        raise
    return {**result, "archive": str(archive), "omitted_count": len(omitted)}


def archive_content(z):
    infos = z.infolist()
    if not 1 <= len(infos) <= MAX_FILES + 1:
        raise ValueError("備份檔案數不合理")
    paths = [i.filename for i in infos]
    alias_check(paths)
    if MANIFEST not in paths:
        raise ValueError("缺少 IWT 備份清單，非本工具備份")
    total = 0
    for info in infos:
        mode = (info.external_attr >> 16) & 0xffff
        if info.orig_filename != info.filename or info.is_dir() or stat.S_IFMT(mode) not in (0, stat.S_IFREG) or info.external_attr & 0x10 or info.flag_bits & 1:
            raise ValueError(f"備份包含非普通檔案或加密檔案：{info.filename}")
        if info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
            raise ValueError("備份壓縮方式不支援")
        if info.file_size > (MAX_MANIFEST if info.filename == MANIFEST else MAX_FILE):
            raise ValueError("備份項目過大")
        total += info.file_size
        if info.filename != MANIFEST and not permitted(info.filename):
            raise ValueError(f"備份包含非專案檔案：{info.filename}")
    if total > MAX_TOTAL + MAX_MANIFEST:
        raise ValueError("備份展開尺寸過大")
    manifest = json.loads(z.read(MANIFEST))
    if not isinstance(manifest, dict) or set(manifest) != {"kind", "mode", "created_utc", "files"} or manifest["kind"] != FORMAT or manifest["mode"] not in ("full", "lean"):
        raise ValueError("備份清單格式不支援")
    if not isinstance(manifest["created_utc"], str) or not isinstance(manifest["files"], list):
        raise ValueError("備份清單欄位錯誤")
    rows = manifest["files"]
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"path", "bytes", "sha256"} or type(row["bytes"]) is not int or not isinstance(row["sha256"], str) or not re.fullmatch("[0-9a-f]{64}", row["sha256"]) or not 0 <= row["bytes"] <= MAX_FILE:
            raise ValueError("備份檔案清單格式錯誤")
    names = [r["path"] for r in rows]
    alias_check(names)
    index = {i.filename: i for i in infos}
    if set(names) != set(paths) - {MANIFEST} or REQUIRED - set(names):
        raise ValueError("備份清單與 ZIP 項目不一致／核心檔案缺漏")
    if any(index[r["path"]].file_size != r["bytes"] for r in rows):
        raise ValueError("備份宣告長度與 ZIP 不一致")
    if index["docs/assets.csv"].file_size > MAX_MANIFEST:
        raise ValueError("素材清單過大")
    approved, listed = load_register(z.read("docs/assets.csv"))
    needed = listed if manifest["mode"] == "full" else approved
    if needed - set(names) or any(not included(p, manifest["mode"], approved) for p in names):
        raise ValueError("備份的素材範圍與清單不一致")
    return manifest


def verify(archive, progress=None):
    with zipfile.ZipFile(archive, "r") as z:
        manifest = archive_content(z)
        for i, row in enumerate(manifest["files"], 1):
            if progress:
                progress(f"驗證 {i}/{len(manifest['files'])} {row['path']}")
            with z.open(row["path"]) as inp:
                if stream_digest(inp, limit=row["bytes"]) != (row["bytes"], row["sha256"]):
                    raise ValueError(f"SHA-256 或長度不符：{row['path']}")
    return {"kind": FORMAT, "mode": manifest["mode"], "file_count": len(manifest["files"]), "bytes": sum(r["bytes"] for r in manifest["files"]), "verified": True}


def restore(archive, target, progress=None):
    # A new folder is mandatory. Verify first; even during restore hashes are checked again.
    target = new_target(target)
    result = verify(archive, progress)
    owned = False
    try:
        target.mkdir(mode=0o700)
        owned = True
        with zipfile.ZipFile(archive, "r") as z:
            manifest = archive_content(z)
            for row in manifest["files"]:
                rel = row["path"]
                if progress:
                    progress(f"還原 {rel}")
                dst = target.joinpath(*rel.split("/"))
                dst.parent.mkdir(parents=True, exist_ok=True)
                # Never use ZipFile.extract/extractall; no archival permission restoration.
                with z.open(rel) as inp, dst.open("xb") as out:
                    if stream_digest(inp, out, limit=row["bytes"]) != (row["bytes"], row["sha256"]):
                        raise ValueError(f"SHA-256 或長度不符：{rel}")
        if (manifest["mode"], len(manifest["files"]), sum(r["bytes"] for r in manifest["files"])) != (result["mode"], result["file_count"], result["bytes"]):
            raise ValueError("備份檔在還原中被更換")
    except BaseException:
        if owned:
            shutil.rmtree(target)
        raise
    return {**result, "restored_to": str(target)}


def gui():
    import queue
    import threading
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    try:
        window = tk.Tk()
    except tk.TclError as exc:
        raise RuntimeError("無法啟動圖形介面。請使用命令列 create、verify 或 restore。") from exc
    window.title("IWT | 離線專案備份與還原")
    window.geometry("720x550")
    window.minsize(620, 460)
    frame = ttk.Frame(window, padding=16)
    frame.pack(fill="both", expand=True)
    ttk.Label(frame, text="專案備份與還原", font=("TkDefaultFont", 16, "bold")).pack(anchor="w")
    ttk.Label(frame, text="離線｜不需要登入或 AI｜不覆蓋原稿｜不執行備份中的程式").pack(anchor="w", pady=(0, 12))
    source = tk.StringVar(value=str(ROOT))
    mode = tk.StringVar(value="full")
    row = ttk.Frame(frame)
    row.pack(fill="x")
    ttk.Label(row, text="工作目錄").pack(side="left")
    ttk.Entry(row, textvariable=source).pack(side="left", fill="x", expand=True, padx=6)
    def choose_source():
        p = filedialog.askdirectory()
        if p:
            source.set(p)
    ttk.Button(row, text="選擇", command=choose_source).pack(side="left")
    ttk.Radiobutton(frame, text="完整專案（保留美術原件、候選與核准素材，建議選擇）", variable=mode, value="full").pack(anchor="w", pady=(12, 2))
    ttk.Radiobutton(frame, text="精簡專案（只保留引擎核准媒體；不保證圖錄和完整驗收）", variable=mode, value="lean").pack(anchor="w")
    toolbar = ttk.Frame(frame)
    toolbar.pack(fill="x", pady=10)
    log = tk.Text(frame, wrap="word", height=12, state="disabled")
    log.pack(fill="both", expand=True)
    q = queue.Queue()
    busy = False
    buttons = []

    def append(message):
        log.configure(state="normal")
        log.insert("end", message + "\n")
        log.see("end")
        log.configure(state="disabled")

    def run(fn):
        nonlocal busy
        if busy:
            return
        busy = True
        for button in buttons:
            button.state(["disabled"])
        append("開始作業…")
        def work():
            try:
                result = fn(lambda p: q.put(("progress", p)))
                description = f"完成：{result['file_count']} 個檔案、{result['bytes']/1048576:.1f} MiB，SHA-256 全數驗證通過。"
                if result.get("archive"):
                    description += "\n備份：" + result["archive"]
                if result.get("restored_to"):
                    description += "\n還原位置：" + result["restored_to"]
                q.put(("success", description))
            except Exception as exc:
                q.put(("error", str(exc)))
        threading.Thread(target=work, daemon=True).start()

    def create():
        value = filedialog.asksaveasfilename(defaultextension=".zip", initialfile="IWT-Backup-" + datetime.now().strftime("%Y%m%d-%H%M%S") + ".zip", filetypes=[("ZIP 備份", "*.zip")])
        if value:
            src, chosen_mode = source.get(), mode.get()
            run(lambda p: snapshot(src, value, chosen_mode, p))

    def select_zip(action):
        path = filedialog.askopenfilename(filetypes=[("ZIP 備份", "*.zip")])
        if not path:
            return
        if action == "verify":
            run(lambda p: verify(path, p))
        else:
            parent = filedialog.askdirectory(title="選擇還原上層資料夾")
            if not parent:
                return
            target = Path(parent) / ("IWT-Restored-" + datetime.now().strftime("%Y%m%d-%H%M%S"))
            if messagebox.askyesno("還原至新資料夾", str(target) + "\n不會覆寫現有專案。"):
                run(lambda p: restore(path, target, p))

    def poll():
        nonlocal busy
        for _ in range(100):
            try:
                kind, message = q.get_nowait()
            except queue.Empty:
                break
            append(message)
            if kind != "progress":
                busy = False
                for button in buttons:
                    button.state(["!disabled"])
                if kind == "error":
                    messagebox.showerror("作業未成功", message)
                else:
                    messagebox.showinfo("作業完成", "已完成；詳細資訊見紀錄。")
        window.after(80, poll)

    for label, action in [("建立備份", create), ("驗證備份", lambda: select_zip("verify")), ("還原到新資料夾", lambda: select_zip("restore"))]:
        b = ttk.Button(toolbar, text=label, command=action)
        b.pack(side="left", padx=4)
        buttons.append(b)
    def close():
        if busy:
            messagebox.showinfo("請稍候", "作業進行中，請等待完成。")
        else:
            window.destroy()
    window.protocol("WM_DELETE_WINDOW", close)
    poll()
    window.mainloop()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action")
    sub.add_parser("gui")
    for action in ("scan", "create"):
        s = sub.add_parser(action)
        s.add_argument("--source", type=Path, default=ROOT)
        s.add_argument("--mode", choices=["full", "lean"], default="full")
        if action == "create":
            s.add_argument("archive", type=Path)
    for action in ("verify", "restore"):
        s = sub.add_parser(action)
        s.add_argument("archive", type=Path)
        if action == "restore":
            s.add_argument("destination", type=Path)
    a = p.parse_args(argv)
    try:
        if a.action in (None, "gui"):
            gui()
            return 0
        result = {
            "scan": lambda: scan(a.source, a.mode),
            "create": lambda: snapshot(a.source, a.archive, a.mode),
            "verify": lambda: verify(a.archive),
            "restore": lambda: restore(a.archive, a.destination),
        }[a.action]()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, ImportError, RuntimeError, zipfile.BadZipFile, KeyError, TypeError) as exc:
        print("FAIL: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
