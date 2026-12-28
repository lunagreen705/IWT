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
    profiles = table("cast.rpy", "iwt_profiles")
    lines = table("traces.rpy", "iwt_stay_lines")
    cast = (ROOT / "docs/world-and-cast.md").read_text(encoding="utf-8")
    play = (ROOT / "docs/play.md").read_text(encoding="utf-8")
    check([row[0] for row in profiles] == list(lines) and len(lines) == 6, "cast and voice codes")
    for actor, name, code, colour, _, _, _ in profiles:
        check(name in cast and code in cast and lines[actor] in play, "cast " + code)
        check(re.fullmatch(r"#[0-9a-f]{6}", colour), "cast colour")
    from cue_sheet import cue_rows
    cuesheet = list(cue_rows())
    check([n for n, _, _, start, *_ in cuesheet if start] == [1, 8, 20, 38, 54, 68], "cue anchors")
    check([r[0] for r in cuesheet if r[5]] == [20, 21, 22, 38, 54, 55, 68, 70], "camera cuts")
    check(len(cuesheet) == 72 and all(not row[8] or row[3] for row in cuesheet), "repeat-free cue sheet")
    schedule = table("inquiry.rpy", "iwt_schedule")
    evidence = table("inquiry.rpy", "iwt_evidence")
    check([node[0] for node in schedule.values()] == ["白天", "黃昏", "深夜"], "schedule")
    check([node[4] for node in schedule.values()] == [(), ("W-17",), ("W-17", "revisions")], "clue gates")
    for area, locations in table("inquiry.rpy", "iwt_places"):
        check(area in cast and all(place in cast for place in locations), "location " + area)
    nodes = (ROOT / "game/traces.rpy").read_text(encoding="utf-8") + (ROOT / "game/search.rpy").read_text(encoding="utf-8")
    for phase, location, name, label, required in schedule.values():
        check(set(required) <= set(evidence) and f"label {label}:" in nodes, label)
    menu = (ROOT / "game/menu.rpy").read_text(encoding="utf-8")
    title = menu.split("screen main_menu():", 1)[1].split("screen iwt_studies():", 1)[0]
    title_lines = re.findall(r'^    text "([^"]+)" size \d+ ', title, re.M)
    check(title_lines == ["我也想知道", "I WONDER, TOO"], "single bilingual title")
    opening = TARGET.read_text(encoding="utf-8")
    markers = re.findall(r'\$ save_name = "開場 (\d+) ／ ', opening)
    pages = len(re.findall(r"^    iwt_voice ", opening, re.M))
    check([int(n) for n in markers] == list(range(1, pages + 1)), "opening page numbers")
    page_list = list(range(1, pages + 1))
    check([int(n) for n in re.findall(r"^label iwt_page_(\d+):", opening, re.M)] == page_list, "resume labels")
    check([int(n) for n in re.findall(r"iwt_set_page\((\d+)\)", opening)] == page_list, "camera anchors")
    angles = table("stage.rpy", "iwt_shots")
    check(list(angles) == [20, 21, 22, 38, 54, 55, 68, 70], "04-B camera sequence")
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
    from build_catalog import PREVIEW
    check({data[0] for data in angles.values()} == PREVIEW, "preview IDs")
    for asset, alpha, fade, zoom in angles.values():
        check(asset in rows and 0 < alpha <= 1 and 0 <= fade <= 2 and type(zoom) is bool, "shot " + asset)
        paths[asset] = f"game/art/stage/{asset}.png"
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
