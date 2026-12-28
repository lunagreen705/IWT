"""Check the shared emotional cues and transparent animation atlases without Ren'Py."""
import ast
import re
import struct
import textwrap

from build_opening import ROOT, SCRIPT, read_cues, screenplay, passages


def check_ink(check, dialogue):
    check(SCRIPT.read_bytes() == screenplay().encode("utf-8"), "writing/opening.md")
    main = (ROOT / "game/script.rpy").read_text(encoding="utf-8")
    for path in ("README.md", "HANDOFF.md", "web/index.html", "web/06.html", "game/script.rpy"):
        content = (ROOT / path).read_text(encoding="utf-8")
        check("我也想知道" in content and "i wonder, too" in content.lower(), path)
    opening = (ROOT / "game/opening.rpy").read_text(encoding="utf-8")
    dialogue_rows = [ast.literal_eval(line.strip().removeprefix("iwt_voice "))
                     for line in opening.splitlines() if line.strip().startswith("iwt_voice ")]
    check("\n".join(dialogue_rows).splitlines() == passages(), "04-B dialogue text and order")
    menu = (ROOT / "game/menu.rpy").read_text(encoding="utf-8")
    check("use iwt_ink(motif)" in main and "persistent.iwt_geometry" in main, "reading switch")
    for flag in ("iwt_geometry", "iwt_reduced"):
        for value in (True, False):
            check(f'SetField(persistent, "{flag}", {value})' in menu, flag)
    ui = (ROOT / "game/lamp_ui.rpy").read_text(encoding="utf-8")
    check('DynamicDisplayable(iwt_ink_frame, "margin")' in ui, "margin cue")
    ink = (ROOT / "game/ink.rpy").read_text(encoding="utf-8")
    code = textwrap.dedent(ink.split("init python:")[1].split("screen iwt_ink")[0])
    tables = {stmt.targets[0].id: ast.literal_eval(stmt.value)
              for stmt in ast.parse(code).body if isinstance(stmt, ast.Assign) and isinstance(stmt.targets[0], ast.Name)}
    sheets, colors = tables["iwt_sheets"], tables["iwt_ink_colors"]
    cues = read_cues()
    check([s["name"] for s in cues] == ["好奇", "欣喜", "頁邊"], "cue groups")
    rows = passages()
    for item in cues[:2]:
        sample = [cue["s"] for cue in item["lines"]]
        start = rows.index(sample[0])
        check(rows[start:start + len(sample)] == sample, item["name"])
    margin = [dict(c) for c in cues[2]["lines"]]
    for line in margin:
        line.pop("ms")
        line.pop("form", None)
    for expected, old in zip(margin, dialogue):
        check(all(old[k] == v for k, v in expected.items()), "web/04 and 06 dialogue mismatch")
    check(len(margin) == len(dialogue) == 7, "margin count")
    active = [c for item in cues for c in item["lines"] if c.get("color")]
    check([c["form"] for c in active] == ["seek", "rise", "margin"], "effect sequence")
    check({c["form"]: c["color"].upper() for c in active} == colors, "cue colours")
    check(set(colors) == set(sheets), "cue atlases")
    for motif, (path, x, y, w, h, cols, count) in sheets.items():
        with (ROOT / "game" / path).open("rb") as stream:
            header = stream.read(26)
        check(header[:8] == b"\x89PNG\r\n\x1a\n" and header[25] == 6, path)
        dims = struct.unpack(">II", header[16:24])
        check(dims == (w * cols, h * ((count + cols - 1) // cols)), path)
        check(min(x, y) >= 0 and x+w <= 1280 and y+h <= 720, motif)
    player = (ROOT / "web/06.html").read_text(encoding="utf-8")
    assets = re.findall(r'"(?:rain|glass|classmate|sister)": "([^"]+)"', player)
    check(len(assets) == 4 and all((ROOT / "web" / a).is_file() for a in assets), "web assets")
    print("OK 04-B screenplay, web cues, colour switch and 3 RGBA animation atlases")
