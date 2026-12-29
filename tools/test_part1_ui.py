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
for c in data["chapters"][1:]: # current ch1–13; the active opening has separate full-screen layout below
    for b in c["blocks"]:
        if b["kind"] == "direction":
            continue
        rows = b["text"].splitlines() if b["kind"] == "menu" else [b["text"]]
        for text in rows:
            count += 1
            for index,large in enumerate((False, True)):
                for portrait,left in ((False,64),(True,208)):
                    top,size,width,height,overflow = layout(text,large,portrait)
                    assert 300 <= top <= 400 and 27 <= size <= 33
                    assert left+width <= 1100 and top+59+height <= 636
                    assert type(overflow) is bool
                    scrolls[index] += int(overflow)
# The active, original 72-page DOS opening renders separately above the
# main reading controls. Test conservative CJK bounds at both font sizes,
# including terminal multi-line prompts, without assuming western glyph widths.
old=json.loads((ROOT/'writing/dos-010-opening.json').read_text(encoding='utf-8'))["pages"]
assert len(old)==72
for page,text in enumerate(old,1):
    for size in (32,38):
        top=62 if page in (1,8) else 207
        capacity=1030//size-2
        lines=sum(max(1,(len(row)+capacity-1)//capacity) for row in text.splitlines())
        assert top+lines*(size+12)<=632,(page,size)
# Geometry is program-specific and must leave controls unoccluded; native
# screenshots prove actual final placement and 1280x720 readable text.
assert 'id "p1_fx_rise"' in ui and 'id "p1_fx_seek"' in ui
assert 'id "p1_dos_amber_border"' in ui and 'id "p1_dos_text_frame"' in ui
assert 'matrixcolor=SaturationMatrix(0.0)' in ui
assert 'iwt_part1_dos_line_color()' in ui and 'font lamp_font' in ui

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
assert 'DOS 0.10｜私人驗收' in main and '原型新遊戲' in main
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
print("Part1 DOS RC UI: 72 opening pages and %d ch1–13 source rows, long text scroll policy at both font sizes, %r source rows use conservative scroll; main menu, identity, controls, native save wiring OK (static)" % (count,scrolls))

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


# DOS 0.10 native layout and VFX contracts. Exercise the pure runtime
# helpers with a minimal engine token stub; real screen pixels and native
# input/save/rollback semantics are covered by the native QA suite.
from types import ModuleType, SimpleNamespace
import sys

dos = (ROOT / "game/part1_dos.rpy").read_text(encoding="utf8")
dos_init = textwrap.dedent(dos.split("init python:\n", 1)[1].split("\ndefine iwt_p1_dos_caret",1)[0])
token_stub = ModuleType("renpy.text.textsupport")
token_stub.TAG, token_stub.TEXT, token_stub.DISPLAYABLE = "tag", "text", "displayable"
sys.modules["renpy.text.textsupport"] = token_stub
calls = []
config = SimpleNamespace(custom_text_tags={}, self_closing_custom_text_tags={}, history_callbacks=[])
prefs = SimpleNamespace(text_cps=14)
persistent = SimpleNamespace(iwt_geometry=True, iwt_reduced=False, iwt_part1_large=False)
engine = SimpleNamespace(loadable=lambda p: True, is_skipping=lambda: False,
                         in_rollback=lambda: False, music=SimpleNamespace(play=lambda *a, **kw: calls.append((a, kw))))
dos_scope = {
    "config": config, "renpy": engine, "persistent": persistent, "preferences": prefs,
    "iwt_mode": "part1", "iwt_part1_opening_page": 0, "iwt_part1_text_fx_kind": None,
    "iwt_part1_fx_settled": False, "iwt_part1_restore_pending": False,
    "iwt_part1_motion_quiet": lambda: False, "iwt_media": lambda a: "approved/" + a,
    "iwt_sheets": {"rise": ("rise", 0,0,0,0,5,26), "seek": ("seek",0,0,0,0,4,28)},
    "Null": lambda **kw: kw,
}
class MockStore:
    def __setattr__(self, key, value):
        dos_scope[key] = value
dos_scope["store"] = MockStore()
exec(compile(dos_init, "part1-dos-runtime", "exec"), dos_scope)
set_fx = dos_scope["iwt_part1_text_fx"]
line_color = dos_scope["iwt_part1_dos_line_color"]
geometry = dos_scope["iwt_part1_dos_geometry_enabled"]
format_text = dos_scope["iwt_part1_dos_text"]
assert line_color() == "#EDF1F3" and not geometry()
for fx, color in (("rise","#FFE383"), ("seek","#A3E5C1"), ("amber","#FFC078"), (None,"#EDF1F3")):
    set_fx(fx)
    assert line_color() == color and not dos_scope["iwt_part1_fx_settled"]
try:
    set_fx("unreviewed")
except ValueError:
    pass
else:
    raise AssertionError("Unapproved VFX kind accepted")
# P28 and P47 only: text tags do not mutate authored lines or other pages.
rise = "但我卻如此欣喜。"
seek = "好奇好奇好奇好奇，為什麼有些人能把自我的世界，從裡面變出多少我從沒見過的風景。"
dos_scope["iwt_part1_opening_page"] = 28
set_fx("rise")
assert format_text(rise) == rise + "{iwt_dos_rise_hold}"
hold = config.self_closing_custom_text_tags["iwt_dos_rise_hold"]("iwt_dos_rise_hold", "")
assert hold[0][0] == "tag" and hold[0][1].startswith("cps=") and hold[1][0] == "displayable"
assert abs(1 / float(hold[0][1].split("=")[1]) + len(rise)/14 - 26/12) < 0.0001
assert format_text("實在殘忍。") == "實在殘忍。"
dos_scope["iwt_part1_opening_page"] = 47
set_fx("seek")
assert format_text(seek) == "{iwt_dos_seek}" + seek + "{/iwt_dos_seek}"
tag = config.custom_text_tags["iwt_dos_seek"]
tokens = tag("iwt_dos_seek", "", [("text", seek)])
assert "".join(text for kind,text in tokens if kind=="text") == seek
assert [t for k,t in tokens if k=="tag" and t.startswith("cps=")] == ["cps=5","cps=7","cps=10","cps=14"]
for flag in ("iwt_reduced","iwt_part1_large"):
    setattr(persistent, flag, True)
    assert not geometry() and tag("iwt_dos_seek", "", [("text", seek)]) == [("text",seek)]
    assert line_color()=="#A3E5C1"  # motion setting is not a colour override
    setattr(persistent, flag, False)
persistent.iwt_geometry=False
assert tag("iwt_dos_seek", "", [("text", seek)]) == [("text",seek)]
persistent.iwt_geometry=True
history = config.history_callbacks[0]
entry = SimpleNamespace(what=format_text(seek))
history(entry)
assert entry.what == seek
assert geometry()
dos_scope["iwt_part1_dos_callback"]("slow_done")
assert dos_scope["iwt_part1_fx_settled"]
set_fx(None)
dos_scope["iwt_part1_opening_page"]=1
prompt = "> 國立高等工業預科學院｜中央教務終端 04-B\n> 項目：寄宿生學期分流志願填報\n> 請依標準清單輸入您的預計去向：_"
entry.what = format_text(prompt)
assert not entry.what.endswith("_")
history(entry)
assert entry.what == prompt
dos_scope["iwt_part1_opening_page"]=0
assert format_text(seek)==seek and format_text(prompt)==prompt

dos_scope["iwt_part1_dos_capsule_pair"]()
dos_scope["iwt_part1_dos_door_pair"]()
assert [kw["channel"] for a,kw in calls] == ["sound","iwt_detail","sound","iwt_detail"]
assert calls[3][0][0] == ["<silence 0.46>","approved/sfx_capsule_roll"]
engine.is_skipping=lambda: True
dos_scope["iwt_part1_dos_capsule_pair"]()
dos_scope["iwt_part1_dos_door_pair"]()
assert len(calls)==4
engine.is_skipping=lambda: False
dos_scope["iwt_part1_restore_pending"]=True
dos_scope["iwt_part1_dos_capsule_pair"]()
dos_scope["iwt_part1_dos_door_pair"]()
assert len(calls)==4
# New inner portrait leaves room for a prompt and the full native scrollable
# text body. No speaker identity is synthesized for the anonymous role.
for large in (False,True):
    top,size,width,height,overflow=layout("長文測試。" * 100,large,True)
    assert 208+width<=1100 and top+59+height<=636 and overflow
assert 'matrixcolor=SaturationMatrix(0.0)) id "p1_dos_portrait"' in ui
assert 'id "p1_fx_rise"' in ui and 'id "p1_fx_seek"' in ui
assert 'id "p1_dos_amber_border"' in ui
assert 'id "p1_dos_text_frame"' in ui and 'id "p1_dos_prompt"' in ui
assert "iwt_part1_text_fx_kind" not in ui.split("screen iwt_part1_choices(items):",1)[1].split("screen iwt_part1_storage_keys():",1)[0]
print("DOS 0.10 native UI: exact source tags/history, 5/7/10/14 cadence, gold timing, static/reduced colour, paired audio, portrait bounds, neutral choice frame checked (static)")

assert 'key "K_a" action items[0].action' in ui and 'key "K_b" action items[1].action' in ui
assert 'key "K_m" action Preference("all mute", "toggle")' in ui
assert 'if not choosing:\n        key "K_a" action Preference("auto-forward", "toggle")' in ui
