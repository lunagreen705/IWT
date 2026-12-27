"""Offline consistency checks. For engine-specific syntax use the Ren'Py launcher."""
from pathlib import Path
from hashlib import sha256
import argparse
import ast
import json
import re
import struct
import textwrap
from check_handoff import verify_handoff
from fonts import NAME, FULL, FONTDIRS, original
from build_opening import ROOT, TARGET, passages, render


def check(value, hint):
    if not value:
        raise SystemExit("FAIL " + str(hint))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_project(base=None):
    try:
        verify_handoff(ROOT, base)
    except (FileNotFoundError, ValueError) as exc:
        raise SystemExit(f"FAIL {exc}") from None
    check(TARGET.read_bytes() == render().encode("utf-8"), "opening.rpy")
    chunks = passages()
    check(chunks and max(map(len, chunks)) <= 110, "opening length")
    print("Opening paragraphs:", len(chunks))
    archive = json.loads((ROOT / "tools/archive.json").read_text(encoding="utf-8"))
    check(len(archive) == 4, "archive count")
    fullsha = sha256(original()).hexdigest()
    compactsha = (ROOT / "vendor/noto/subset.sha256").read_text().strip()
    for folder in FONTDIRS:
        check(digest(folder / NAME) in (FULL, compactsha), folder)
    for name, report in archive.items():
        for rel, expected in report["files"].items():
            actual = fullsha if rel.endswith("/" + NAME) else digest(ROOT / "renpy" / rel)
            check(actual == expected, rel)
        print("OK", name, len(report["files"]))
    game = ROOT / "game"
    for src in game.glob("*.rpy"):
        text = src.read_text(encoding="utf-8")
        for rel in re.findall(r'"((?:fonts|art)/[^"]+)"', text):
            check((game / rel).is_file(), rel)
        for ln in text.splitlines():
            if ln.startswith(("define ", "default ", "image ")):
                ast.parse(ln.split(" = ", 1)[1], mode="eval")
            if ln.strip().startswith("$ "):
                ast.parse(ln.strip()[2:])
    ui = (game / "lamp_ui.rpy").read_text(encoding="utf-8")
    block = textwrap.dedent(ui.split("init python:")[1].split("screen lamp_sisters")[0])
    data = ast.literal_eval(ast.parse(block).body[0].value)
    for key, art in (("classmate", "art/scarf.png"), ("sister", "art/book.png")):
        filename, crops = data[key]
        check(filename == art and len(crops) == 3, key)
        for index, (x, y, side) in enumerate(crops):
            check(index * 512 <= x and x + side <= (index + 1) * 512 and 0 <= y <= 1024 - side, key)
        check(struct.unpack(">II", (game / art).read_bytes()[16:24]) == (1536, 1024), art)
    web = (ROOT / "web/04.html").read_text(encoding="utf-8")
    cues = json.loads(re.search(r"const lines=(\[.*?\]);", web, re.S)[1])
    script = (game / "script.rpy").read_text(encoding="utf-8")
    dialogue = re.findall(r'\$ lamp_step, classmate_pose, sister_pose = (\d+), (\d), (\d)\s+(classmate|sister) "([^"]+)"', script)
    check(len(cues) == len(dialogue) == 7, "sisters")
    for i, ((no, c, s, actor, text), cue) in enumerate(zip(dialogue, cues), 1):
        check((int(no), int(c), int(s), actor) == (i, cue["classmate"], cue["sister"], cue["speaker"]), i)
        expected = cue["s"]
        if cue.get("color"):
            expected = "{color=" + cue["color"].upper() + "}" + expected + "{/color}"
        check(text == expected, i)
    for doc in [*ROOT.rglob("*.md"), *ROOT.glob("web/*.html")]:
        src = doc.read_text(encoding="utf-8")
        for match in re.findall(r'(?:\]\(|src="|href=")([^)"]+)(?:\)|")', src):
            if "://" not in match:
                check((doc.parent / match.split("#")[0]).exists(), str(doc) + " / " + match)
    print("Sister dialogue and thumbnails, local links, asset references OK")
    print("Distinct PNG files:", len({digest(p) for p in ROOT.rglob("*.png")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="升版前的 Git 提交，用來比對交接摘要")
    check_project(parser.parse_args().base)
