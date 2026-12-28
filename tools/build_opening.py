"""Build the readable screenplay and Ren'Py reading copy from the author's 04-B manuscript."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "writing/opening-04-b.txt"
SCRIPT = ROOT / "writing/opening.md"
TARGET = ROOT / "game/opening.rpy"
CUES = ROOT / "web/ink/cues.js"
LOCATIONS = ("04-B", "舊終端機室", "舊校舍長廊", "拱窗", "長廊")
LAYERS = ("二", "一", "一", "三", "一")


def read_cues():
    data = CUES.read_text(encoding="utf-8").strip()
    return json.loads(data.removeprefix("const sections=").removesuffix(";"))


def source_lines():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    if lines[0] != "新的開場白" or not lines[-1].startswith("（開場白結束／"):
        raise ValueError("請保留 04-B 標題與開場白結束指示")
    return lines[1:]


def events():
    """Keep scene and sound notes out of the first-person reading. Group related terminal rows."""
    scene = -1
    pending = []
    for line in source_lines():
        if line.startswith("> "):
            pending.append(line)
            continue
        if pending:
            yield "terminal", pending
            pending = []
        if not line:
            continue
        if line.startswith("【畫面｜"):
            scene += 1
            if scene >= len(LAYERS) or not line.startswith("【畫面｜層次" + LAYERS[scene] + "："):
                raise ValueError("請核對畫面順序與 LOCATIONS")
            yield "scene", LOCATIONS[scene]
        elif line.startswith("（") and line.endswith("）"):
            yield "direction", line
        else:
            yield "voice", [line]
    if scene + 1 != len(LOCATIONS) or pending:
        raise ValueError("開場場次或終端段落不完整")


def passages():
    return [row for kind, rows in events() if kind in ("voice", "terminal") for row in rows]


def screenplay():
    body = ["# 我也想知道　／　開場 04-B",
            "[作者原稿](opening-04-b.txt) · [01 人物設定](../docs/protagonist.md) · [顯色演出](../docs/interface.md)",
            "本頁由原稿產生。括號內為演出提示，引用段落為教務終端顯示。"]
    for line in source_lines():
        if line:
            body.append(("## " if line.startswith("【畫面｜") else "") + line)
    return "\n\n".join(body) + "\n"


def render():
    cues = read_cues()
    highlights = {entry["s"]: entry["form"] for scene in cues[:2] for entry in scene["lines"] if "form" in entry}
    body = ["# 由 writing/opening-04-b.txt 產生。修改原稿後請執行 python3 tools/build_opening.py。",
            "label iwt_opening:", "    $ iwt_motif = None"]
    stage_ids = dict(zip(LOCATIONS, ("op01_terminal", "op02_room", "op03_corridor", "op04_window", "op05_return")))
    page = 0
    used = []
    index = {}
    for kind, data in events():
        if kind == "scene":
            body.extend(["", '    $ iwt_location = "' + data + '"'])
            location, stage = data, stage_ids[data]
            body.append(f'    $ iwt_enter("{stage}")')
        elif kind == "direction":
            body.append("    # " + data)
        else:
            if any(any(c in text for c in ('"', chr(92), '[', '{', '%')) for text in data):
                raise ValueError("請先處理 Ren’Py 特殊字元：" + str(data))
            motif = "terminal" if kind == "terminal" else highlights.get(data[0])
            page += 1
            if kind == "terminal" and "錯誤代碼 09" in data[0]:
                stage = "op01_error09"
                body.append('    $ iwt_enter("op01_error09")')
            index[page] = (location, stage, motif, data[0][:30])
            body.append(f'    $ save_name = "開場 {page:02d} ／ " + iwt_location')
            if motif:
                body.append(f'    $ iwt_motif = "{motif}"')
                used.append(motif)
            body.append(f"    $ iwt_set_page({page})")
            body.append(f"label iwt_page_{page:02d}:")
            body.append('    iwt_voice "' + r"\n".join(data) + '"')
            if motif:
                body.append("    $ iwt_motif = None")
    if used != ["terminal", "terminal", "rise", "seek"]:
        raise ValueError("請同步 04-B 終端與 web/ink/cues.js 的兩句顯色台詞")
    body += ["    $ iwt_enter(None)", "    $ iwt_page = 0", "    $ iwt_timepoint('扉頁')",
             "    $ iwt_remember('opening', 'window_card')",
             "    $ preferences.afm_enable = False", "    $ renpy.stop_skipping()", "label iwt_resume_chapter:", '    $ save_name = "第一章 ／ 扉頁"',
             "    scene iwt dark", "    if not persistent.iwt_reduced:", "        with fade",
             "    call screen iwt_chapter_one", '    if _return == "day":', "        jump iwt_day", "    return", ""]
    body.extend(["# 僅供排演台取用。台詞仍只從 04-B 生成。", "init python:", "    iwt_page_index = {"])
    body.extend(f"        {n}: {entry!r}," for n, entry in index.items())
    body.extend(["    }", ""])
    return "\n".join(body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for path, data in ((TARGET, render()), (SCRIPT, screenplay())):
        if args.check:
            if not path.exists() or path.read_bytes() != data.encode("utf-8"):
                raise SystemExit(f"{path.name} 與原稿不同步")
        else:
            path.write_bytes(data.encode("utf-8"))
    print(len(passages()), "行開場文字")
