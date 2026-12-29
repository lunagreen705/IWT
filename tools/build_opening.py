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
SCENES = (
    "【畫面｜黑白 DOS 終端機】",
    "【畫面｜暗沉寫實的歐陸工業學院】",
    "【畫面｜舊校舍長廊行進】",
    "【畫面｜哥德式彩繪玻璃（首次極克制顯影）】",
    "【畫面｜回到現實長廊】",
)
END_CARD = ("I Wonder, Too", "我也想知道", "PROLOGUE END")
TERMINAL = (
    "國立高等工業預科學院｜中央教務終端 04-B",
    "項目：寄宿生學期分流志願填報",
    "請依標準清單輸入您的預計去向：_",
)
ERROR = "錯誤代碼 09。"
# Preserve the prior 72 reading and save anchors. New adjacent beats share a
# page, with their original line breaks and text kept intact.
JOIN = {
    "游標在螢幕上跳動著。": (".", ". .", ". . ."),
    "真正會讓我停下腳步的，總是那些不在眼前的場域。":
        ("嗯……", "這樣用詞應該對吧。", "你也別糾正了。", "好嗎。"),
    "沒錯。": ("數學家們好像就很常這樣。", "但那外頭的天空不會因此多亮半分，明天清晨的早課鐘聲也不會為了誰慢下一秒。"),
    "每當我靠近一個讓我覺得迷人的人，我總會不知不覺靠近對方身上。": ("當然了，我是說精神上的。",),
    "這聽起來確實有點蠢。": ("不過沒關係。",),
    "報告。": ("距離鎖門還有十分鐘。",),
    "我很想知道。": ("今天晚上，我會先踩到哪位親愛的地雷呢？",),
}


def read_cues():
    data = CUES.read_text(encoding="utf-8").strip()
    return json.loads(data.removeprefix("const sections=").removesuffix(";"))


def source_lines():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    if lines[0] != SCENES[0] or tuple(lines[-3:]) != END_CARD or not lines[-4].startswith("（開場白結束／"):
        raise ValueError("請保留 04-B 五幕、結束指示與三行扉頁")
    return lines


def events():
    """Source is verbatim; page grouping is only presentation, never a rewrite."""
    scene = -1
    lines = [line for line in source_lines()[:-3] if line]
    cursor = 0
    joined = set()
    terminal_seen = False
    while cursor < len(lines):
        line = lines[cursor]
        cursor += 1
        if line.startswith("【畫面｜"):
            scene += 1
            if scene >= len(SCENES) or line != SCENES[scene]:
                raise ValueError("請核對畫面順序與 LOCATIONS")
            yield "scene", LOCATIONS[scene]
        elif line.startswith("（") and line.endswith("）"):
            yield "direction", line
        elif line == TERMINAL[0]:
            if terminal_seen or tuple(lines[cursor:cursor+2]) != TERMINAL[1:]:
                raise ValueError("終端三行文字需完整")
            terminal_seen = True
            yield "terminal", list(TERMINAL)
            cursor += 2
        elif line == ERROR:
            yield "terminal", [line]
        elif line in JOIN:
            trailing = JOIN[line]
            if tuple(lines[cursor:cursor+len(trailing)]) != trailing or line in joined:
                raise ValueError("請核對同頁節拍：" + line)
            joined.add(line)
            yield "voice", [line, *trailing]
            cursor += len(trailing)
        else:
            yield "voice", [line]
    if scene + 1 != len(LOCATIONS) or joined != set(JOIN) or not terminal_seen:
        raise ValueError("開場場次、同頁節拍或終端段落不完整")


def passages():
    return [row for kind, rows in events() if kind in ("voice", "terminal") for row in rows]


def screenplay():
    body = ["# 我也想知道　／　開場 04-B",
            "[作者原稿](opening-04-b.txt) · [01 人物設定](../docs/protagonist.md) · [顯色演出](../docs/interface.md)",
            "本頁由原稿產生。括號內為演出提示，引用段落為教務終端顯示。"]
    for line in source_lines():
        if line:
            body.append(("## " if line.startswith("【畫面｜") else "> " if line in (*TERMINAL, ERROR) else "") + line)
    return "\n\n".join(body) + "\n"


def render():
    cues = read_cues()
    highlights = {entry["s"]: entry["form"] for scene in cues[:2] for entry in scene["lines"] if "form" in entry}
    body = ["# 由 writing/opening-04-b.txt 產生。修改原稿後請執行 python3 tools/build_opening.py。",
            f"define iwt_prologue_end_lines = {END_CARD!r}", "", "label iwt_opening:", "    $ iwt_motif = None"]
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
    if page != 72 or [n for n, item in index.items() if n == 1 or item[1] != index[n-1][1]] != [1, 8, 20, 38, 54, 68]:
        raise ValueError("請保持 72 頁與六個音畫事件錨點")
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
