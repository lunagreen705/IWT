"""把開場原文分段轉成獨立的 Ren'Py 標籤。僅用 Python 標準函式庫。"""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "writing" / "opening.md"
TARGET = ROOT / "game" / "opening.rpy"


def passages():
    blocks = SOURCE.read_text(encoding="utf-8").strip().split("\n\n")
    if not (blocks[0].startswith("# ") and blocks[1].startswith("*開場獨白") and blocks[-1].startswith("*開場獨白結束")):
        raise ValueError("請保留標題、稿次與結尾標記。")
    return blocks[2:-1]


def render():
    body = ["# 由 writing/opening.md 產生。修改原文後執行 python3 tools/build_opening.py。", "label iwt_opening:"]
    for passage in passages():
        if any(c in passage for c in ['"', chr(92), '[', '{', '\n']):
            raise ValueError("每段須為單行純文字。請先確認 Ren'Py 特殊字元的呈現方式。")
        body.append('    iwt_voice "' + passage + '"')
    return "\n".join(body + ["    return", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        if TARGET.read_bytes() != render().encode("utf-8"):
            raise SystemExit("開場與原稿不同步。")
    else:
        TARGET.write_bytes(render().encode("utf-8"))
    print(len(passages()), "段開場文字")
