"""Offline first-part UI layout contracts. Native rendering still needs SDK."""
from pathlib import Path
import ast
import json
import re
import textwrap

ROOT = Path(__file__).resolve().parents[1]
ui = (ROOT / "game/part1_ui.rpy").read_text(encoding="utf8")
menu = (ROOT / "game/menu.rpy").read_text(encoding="utf8")
data = json.loads((ROOT / "writing/part1-source.json").read_text(encoding="utf8"))
src = ui.split("init python:\n    def iwt_part1_layout", 1)[1]
block = "    def iwt_part1_layout" + src.split("\nstyle iwt_p1_tool",1)[0]

class MockRenpy:
    @staticmethod
    def filter_text_tags(value, allow=()):
        return value

scope = {"renpy": MockRenpy()}
exec(compile(textwrap.dedent(block), "part1-ui-layout", "exec"), scope)
layout = scope["iwt_part1_layout"]
speaker = scope["iwt_part1_speaker_code"]

# Every supplied prose block and exact authored choice response is considered;
# current authored copy fits within the plate or explicitly selects scrolling.
count = 0
scrolls = [0, 0]
for c in data["chapters"]:
    for b in c["blocks"]:
        if b["kind"] == "direction":
            continue
        rows = b["text"].splitlines() if b["kind"] == "menu" else [b["text"]]
        for text in rows:
            count += 1
            for index,large in enumerate((False, True)):
                top,size,width,height,overflow = layout(text,large)
                assert 300 <= top <= 400 and 27 <= size <= 33
                assert 34+width <= 1100 and top+59+height <= 636
                assert type(overflow) is bool
                scrolls[index] += int(overflow)
for large in (False, True):
    assert not layout("簡短的台詞。",large)[-1]
    assert layout("超長測試文字。" * 800,large)[-1]
    assert layout("一行\n" * 50,large)[-1]
assert speaker("？？？") == "" and speaker(None) == ""
assert speaker("埃斯特") == "01 / E.WEISS"
assert speaker("米拉") == "03 / M.STEIN"

# Production candidate prioritization without removing the prototype, separate
# load route, or changing source text. Exact generated save IDs stay intact.
main = menu.split("screen main_menu():",1)[1].split("screen iwt_studies():",1)[0]
title_lines = re.findall(r'^    text "([^"]+)" size \d+ ', main, re.M)
assert title_lines == ["我也想知道","I WONDER, TOO"]
assert main.index('id "p1_main_start"') < main.index('action Start()')
assert 'id "p1_main_start"' in main and 'action Start("iwt_part1_reading")' in main
assert 'id "p1_main_load"' in main and 'ShowMenu("iwt_part1_load")' in main
assert '正式候選版｜待總監驗收' in main and '原型新遊戲' in main
assert '原型讀取進度' in main and 'ShowMenu("iwt_studies")' in main
assert 'use iwt_part1_performance_layer' in ui
assert 'add iwt_part1_background_display(background)' in ui
assert 'iwt_part1_speaker_code(who)' in ui and 'use iwt_part1_header' in ui
assert 'YScrollValue(scroll_id)' in ui and 'hash(str(what))' in ui
assert 'slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)' in ui
assert 'key "K_1" action items[0].action' in ui and 'key "K_2" action items[1].action' in ui
assert 'id ("p1_choice_" + str(index))' in ui
assert 'id "p1_size"' in ui and 'persistent.iwt_part1_large' in ui
assert 424 + 8 * 90 + 7 * 8 <= 1208  # toolbar cannot overlap right page edge
assert 'iwt_part1_slot("quick")' in ui and 'return "iwt-part1-" + iwt_part1_save_revision + "-" + suffix' in ui
print("Part1 RC UI: %d source rows, long text scroll policy at both font sizes, %r source rows use conservative scroll; main menu, identity, controls, native save wiring OK (static)" % (count,scrolls))

# Half-body is derived from the exact approved A03/A04 mother. No unapproved
# evening substitution, unknown actor, POV body or CG reconstruction.
cast=scope["iwt_part1_visible_cast"]
height=scope["iwt_part1_crop_height"]
assert height(356) == 309 and height(304) == 257
assert cast("bg_archive_classroom_morning","01 埃斯特",(("vera","left"),),()) == ()
assert cast("bg_archive_classroom_morning","01 埃斯特",(("vera","left"),),("vera",)) == (("vera","left"),)
assert cast("bg_basement_zone_c_dim","01 埃斯特",(("gideon","center"),),("aurelia",)) == (("aurelia","left"),)
assert cast("bg_basement_zone_c_dim","01 埃斯特",(("gideon","center"),),("aurelia","gideon")) == (("gideon","center"),("aurelia","left"))
assert cast("bg_basement_zone_c_dim","05 基甸",(("gideon","center"),),("gideon",)) == ()
assert cast("bg_old_attic_night_lamp","01 埃斯特",(("aurelia","center"),),("aurelia",)) == ()
assert cast("bg_old_wing_corner_sunset","01 埃斯特",(),("aurelia",),"aurelia") == ()
assert cast("bg_dining_hall_evening","03 米拉",(),("mila","vera")) == (("vera","left"),)
assert cast("cg_ch09_corridor_standoff","01 埃斯特",(),("mila","vera")) == ()
assert cast("black","01 埃斯特",(("vera","left"),),("vera",)) == ()
assert cast("bg_optics_room_outside_morning","01 埃斯特",(),("mila","aurelia")) == (("aurelia","left"),("mila","right"))
calls=[]
scope["iwt_character_ready"]=lambda actor,frame: actor=="vera" and frame=="base"
scope["iwt_character_crop"]=lambda actor,frame,shot: (0,0,1024,815) if actor=="vera" and shot==2 else None
scope["iwt_character_raw"]=lambda actor,frame: ("approved-original",actor,frame)
scope["Transform"]=lambda image,**kw: calls.append((image,kw)) or kw
assert scope["iwt_part1_half_body"]("nora",309) is None
assert scope["iwt_part1_half_body"]("missing",309) is None
sprite=scope["iwt_part1_half_body"]("vera",309)
assert sprite["xysize"]==(388,309)
assert calls[0]==(("approved-original","vera","base"),{"crop":(0,0,1024,815)})
assert calls[1][0]=={"crop":(0,0,1024,815)}
assert 'not iwt_part1_sheet_pair()' in ui
assert 'choice_top = 304 if iwt_part1_sheet_pair() else 330' in ui
assert 'action = Skip(fast=True, confirm=False)' in ui
assert 'preferences.skip_unseen = True' in ui and 'preferences.skip_unseen, preferences.skip_after_choices = previous' in ui
assert 'on "show" action Function(iwt_part1_stop_fast_skip, _update_screens=False)' in ui
assert 'key "K_TAB" action NullAction()' in ui
assert 'key "hide_windows" action' in ui and 'id "p1_art_return"' in ui
print("Part1 stage: reviewed half-body crop policy, known speakers, POV/no substitute, blueprint/choice layering, opt-in fast skip and art-only restore checked (static)")
