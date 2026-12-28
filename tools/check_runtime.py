"""Verify generated page markers, stage cues and their asset IDs."""
import ast
import csv
import re
import textwrap

from build_opening import ROOT, TARGET


def table(filename, key):
    block = (ROOT / "game" / filename).read_text(encoding="utf-8").split("init python:", 1)[1]
    body = re.split(r"\n\S", block, 1)[0]
    for stmt in ast.parse(textwrap.dedent(body)).body:
        if isinstance(stmt, ast.Assign) and getattr(stmt.targets[0], "id", None) == key:
            return ast.literal_eval(stmt.value)
    raise ValueError(key)


def check_runtime(check):
    menu = (ROOT / "game/menu.rpy").read_text(encoding="utf-8")
    title = menu.split("screen main_menu():", 1)[1].split("screen iwt_studies():", 1)[0]
    for text in ("我也想知道", "I WONDER, TOO", "寫了兩遍的我", "I WRITE TWICE"):
        check(text in title, "title " + text)
    opening = TARGET.read_text(encoding="utf-8")
    markers = re.findall(r'\$ save_name = "開場 (\d+) ／ ', opening)
    pages = len(re.findall(r"^    iwt_voice ", opening, re.M))
    check([int(n) for n in markers] == list(range(1, pages + 1)), "opening page numbers")
    cues = table("audio.rpy", "iwt_cues")
    plates = table("stage.rpy", "iwt_plates")
    expected = ["op01_terminal", "op01_error09", "op02_room", "op03_corridor", "op04_window", "op05_return"]
    check(re.findall(r'iwt_enter\("([^"]+)"\)', opening) == expected, "stage event count/order")
    check(set(cues) == set(expected) and set(plates) == set(expected[2:]), "stage cue keys")
    check(cues["op04_window"] == (None, None, ("sfx_glass",)), "window silence")
    check(cues["op01_error09"][2] == ("sfx_error09",), "error 09")
    with (ROOT / "docs/assets.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = {row["id"]: row for row in csv.DictReader(stream)}
    paths = {asset: f"game/art/stage/{asset}.png" for asset in plates.values()}
    for music, room, shots in cues.values():
        check(len(shots) <= 2, "SFX channel count")
        for key in (music, room, *shots):
            if key:
                paths[key] = f"game/audio/{key.split('_')[0]}/{key}.ogg"
    for key, path in paths.items():
        check(key in rows, "asset ID " + key)
        if rows[key]["使用"] == "引擎":
            check(rows[key]["路徑"] == path and (ROOT / path).is_file(), key + " / " + path)
    print(f"OK {pages} page markers, {len(cues)} cues, {len(paths)} asset IDs")
