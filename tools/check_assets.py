"""Preflight the shared art/audio inventory without loading Ren'Py."""
import csv
import re
import struct
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = "id,類別,審核,使用,路徑,規格,場景或事件,備註".split(",")
MEDIA = {".png", ".webp", ".jpg", ".jpeg", ".svg", ".mp4", ".wav", ".ogg", ".flac", ".mp3"}


def check_assets(root):
    ids, listed, counts = set(), set(), Counter()
    with (root / "docs/assets.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        if rows.fieldnames != FIELDS:
            raise ValueError("請核對清單欄名與順序")
        for row in rows:
            line = f"第 {rows.line_num} 行"
            if None in row or None in row.values():
                raise ValueError(f"{line} 欄數不符")
            key, state, use, rel = (row[k] for k in ("id", "審核", "使用", "路徑"))
            if not re.fullmatch(r"[a-z][a-z0-9_]*", key) or key in ids:
                raise ValueError(f"{line} ID 重複或格式錯誤 {key}")
            ids.add(key)
            if state not in {"待審", "已完成", "需修正", "尚未製作"} or use not in {"引擎", "網頁", "參考", "待接入"}:
                raise ValueError(f"{line} 請核對審核與使用狀態")
            counts[use] += 1
            if state == "尚未製作":
                if rel or use != "待接入":
                    raise ValueError(f"{line} 未製作項目應留空路徑並列為待接入")
                continue
            path = root / rel
            if (not rel or Path(rel).is_absolute() or not path.resolve().is_relative_to(root)
                    or not path.is_file()):
                raise ValueError(f"{line} 找不到倉庫內的檔案 {rel}")
            listed.add(path.relative_to(root).as_posix())
            if path.suffix.lower() == ".png":
                with path.open("rb") as png:
                    header = png.read(24)
                if len(header) != 24 or not header.startswith(b"\x89PNG\r\n\x1a\n") or header[12:16] != b"IHDR":
                    raise ValueError(f"{line} PNG 檔頭錯誤 {rel}")
                size = "%dx%d" % struct.unpack(">II", header[16:24])
                if row["規格"] != size:
                    raise ValueError(f"{line} {rel} 實際尺寸 {size}")
    files = {p.relative_to(root).as_posix() for folder in ("game/art", "game/audio", "art")
             for p in (root / folder).rglob("*") if p.is_file() and p.suffix.lower() in MEDIA}
    if files - listed:
        raise ValueError("清單漏列 " + ", ".join(sorted(files - listed)))
    return counts


if __name__ == "__main__":
    try:
        counts = check_assets(ROOT)
    except (csv.Error, OSError, ValueError) as exc:
        raise SystemExit(f"FAIL docs/assets.csv {exc}") from None
    print("OK docs/assets.csv", sum(counts.values()), dict(counts))
