"""Verify the cast, cross-media labels and the four original lines used for comparison."""
import json
import re

from build_opening import ROOT, passages


def check_stein(check):
    def read(path):
        return (ROOT / path).read_text(encoding="utf-8")

    cue_file = read("web/stein/cues.js")
    data = json.loads(cue_file.split("const steinCues=", 1)[1].strip().removesuffix(";"))
    rows = passages()
    start = rows.index(data["lines"][0])
    check(data["lines"] == rows[start:start+4], "01 trial excerpts must match 04-B")
    bio = read("docs/stein.md")
    script = read("game/script.rpy")
    ui = read("game/lamp_ui.rpy")
    for key, n, name, code, record in [
            ("classmate", 2, "維拉", "V.STEIN", "STEIN, VERA"),
            ("sister", 3, "米拉", "M.STEIN", "STEIN, MILA")]:
        check(data[key] == dict(id=n, name=name, code=code, record=record), key)
        check(f"{name}・史坦因" in bio and f"{code} / {record}" in bio, record)
        check(f'define {key}_name = "{name}"' in script and code in ui, key + " in game")
    for pair in ("02 × 03", "02 × 01", "03 × 01"):
        check(pair in bio, pair)
    check("use iwt_stein_selector" in read("game/menu.rpy") and "use iwt_stein_frame" in ui, "host controls")
    check(script.count("ctc=iwt_stein_turn") == 2, "both hosts need a turn marker")
    html = read("web/07.html")
    assets = re.findall(r'"(?:rain|clear|classmate|sister)": "([^"]+)"', html)
    assets += re.findall(r'url\("([^"]+)"\)', html)
    check(len(assets) == 5 and all((ROOT / "web" / p).is_file() for p in assets), "07 assets")
    check('href="07.html"' in read("web/index.html"), "07 trial entry")
    with (ROOT / "art/stein.mp4").open("rb") as movie:
        check(movie.read(12)[4:8] == b"ftyp", "07 movie header")
    print("OK Stein sisters, three relationships, 04-B excerpts, 07 trial and assets")
