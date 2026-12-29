"""Compiler and runtime function parity using exact first-part source and a stubbed Ren'Py host."""
from pathlib import Path
from types import SimpleNamespace
import ast
import json
import re
import textwrap
from build_part1 import SOURCE, render, cue_inventory
from part1_bindings import cue_rows
from part1_performance import Performance, BLUEPRINTS, PUSH_NOTE, PUSH_SCENE, REVISION

ROOT=Path(__file__).resolve().parents[1]
data=json.loads(SOURCE.read_text(encoding="utf8"))
cues=cue_rows(data)
assert len(cues)==215
script=render(data)
assert "define iwt_part1_performance_revision" in script
assert script.count("$ iwt_part1_performance_reset()")==15
ops=[]
for line in script.splitlines():
    m=re.match(r"\s*\$ iwt_part1_perform\((.*)\)$",line)
    if m:
        ops.append(ast.literal_eval("("+m[1]+",)"))
assert len(ops)>=100
assert [op[1] for op in ops if op[0]=="effect"]==["gold_align","gold_align","clock_shift"]
assert [op[1] for op in ops if op[0]=="blueprints" and op[1] is not None]==["dual","highlight"]
assert len([op for op in ops if op[0]=="frame"])==14  # first-chapter invitation amber is now a single-line DOS effect
assert len([op for op in ops if op[0]=="silence"])==4
assert [op[1] for op in ops if op[0]=="transition" and op[1] in ("hpunch","vpunch")]==["vpunch","hpunch","vpunch"]  # 0.10 P8 source has no punch
# Five color/text cues: the two old geometry lines, the initial amber
# invitation, and two exact, previously marked Ch5/Ch13 author lines.
# The cue must bracket one and only one actual say; neighboring text is
# never implicitly colored by an actor's chapter frame.
fx=[]
for marker in re.finditer(r'^    \$ iwt_part1_text_fx\("([a-z]+)"\)\n',script,re.M):
    body=script[marker.end():].split('    $ iwt_part1_text_fx(None)',1)[0]
    lines=re.findall(r"^    iwt_p1_\w+ .+$",body,re.M)
    assert len(lines)==1
    fx.append((marker[1],lines[0]))
assert [kind for kind,line in fx]==["rise","seek","amber","amber","violet"]
assert [line.strip().split(' ',1)[1] for _,line in fx[:2]] == ['"但我卻如此欣喜。"', '"好奇好奇好奇好奇，為什麼有些人能把自我的世界，從裡面變出多少我從沒見過的風景。"']
assert "iwt_p1_aurelia" in fx[2][1] and "違禁紅茶" in fx[2][1]
assert "iwt_p1_aurelia" in fx[3][1] and "甚至會偷偷希望這扇 W-17 不要太早被我們找到呢" in fx[3][1]
assert "iwt_p1_aurelia" in fx[4][1] and "謝謝史坦因學妹費心關心" in fx[4][1]
assert '$ iwt_part1_dos_capsule_pair()' not in script # unbound render must stay silent
installed=(ROOT / 'game/part1_reading.rpy').read_text(encoding='utf-8')
# Actual installed assets, never the unbound static script, permit
# environmental and single-beat overlays. Typed operations have an exact
# finite set and no arbitrary source expressions or new permanent flags.
def operations(text, kind):
    return [ast.literal_eval("(" + m.group(1) + ",)") for m in
            re.finditer(r"^\s*\$ iwt_part1_perform\((.*)\)$",text,re.M)
            if ast.literal_eval("(" + m.group(1) + ",)")[0] == kind]
assert all(op[1]=="off" for op in operations(script,"stage_fx"))
# Anomaly explicitly concerns uncertain memory on a dark UI-only scene;
# no invented background is needed. Remaining scene-bound beats fail closed.
assert [op for op in operations(script,"beat_fx") if op[1]!="off"]==[("beat_fx","anomaly",0.15)]
stage=[op for op in operations(installed,"stage_fx") if op[1]!="off"]
assert stage==[("stage_fx","grain",0.12),("stage_fx","window_light",0.22),
              ("stage_fx","rain",0.22),("stage_fx","paper_dust",0.25)]
assert [op for op in operations(installed,"beat_fx") if op[1]!="off"]==[
    ("beat_fx","nora_observe",0.20),("beat_fx","aurelia_outward",0.20),("beat_fx","anomaly",0.15),
    ("beat_fx","nora_reciprocal",0.15),("beat_fx","aurelia_inward",0.22)]
assert operations(installed,"memory_fx")==[("memory_fx","aurelia","first_tea_invite")]
assert operations(installed,"trace_fx")==[("trace_fx","aurelia","first_tea_invite")]
expected_reverse=[("aurelia","attic_tea_response"),("vera","safe_to_speak"),("laurent","exchange_choice"),
                  ("aurelia","review_vow_button"),("aurelia","review_vow_w17")]
assert operations(installed,"reverse_fx")==[("reverse_fx",*x) for x in expected_reverse]
assert operations(installed,"reverse_mark")==[("reverse_mark",*x) for x in expected_reverse]
assert not any(op[1]=="snow" for op in operations(installed,"stage_fx")) # autumn canon: study only
assert installed.count("$ iwt_part1_visited_echo = ()")==1
assert installed.count("$ iwt_part1_reverse_marks = ()")==1
assert not re.search(r"^    \$ iwt_(?:traces|clues)\s*=",installed,re.M)
assert installed.count('$ iwt_part1_dos_capsule_pair()')==1 # installed approved bell/capsule pair
assert '$ iwt_part1_opening_page = 28\n    $ iwt_part1_text_fx("rise")' in script
assert '$ iwt_part1_opening_page = 47\n    $ iwt_part1_text_fx("seek")' in script
assert ('scene',True,False) in ops
assert ('scene',False,True) not in ops # no background assumed merely from manuscript
push=next(r for r in cues if r["text"]==PUSH_SCENE)
bound=render(data,{push["id"]:"bg_approved_corridor"})
assert "$ iwt_part1_perform('scene', False, True)" in bound
assert '$ iwt_part1_bg = "bg_approved_corridor"' in bound
for row in cues:
    if row["text"] in BLUEPRINTS:
        try:render(data,{row["id"]:"prop_wrong_single"})
        except ValueError as e: assert "單個" in str(e)
        else:raise AssertionError("single-image substitution accepted")
director=Performance()
for raw in ("with evil()","show esther_key at mirror_ghost_left","# VFX: execute arbitrary","play music evil", "# 主場框線：06 A.WEBER 錯誤顏色"):
    assert director.compile(raw)[0]==[]
director.compile(PUSH_NOTE)
director.chapter()
assert director.compile(PUSH_SCENE,"bg_approved_corridor")[0][0]==("scene",False,False)
inventory=cue_inventory(data)
assert "已接入核准成對圖紙；原稿選項前並列" in inventory
assert "已接入單句邊緣幾何錯位；風聲拉遠及走時素材待審" in inventory
assert "show esther_key at mirror_ghost_left\t原演出備忘；待核准實作" in inventory

# Exercise actual helper functions extracted from the fixed module. This is
# not a Ren'Py SDK or visual screenshot test; no authored raw code evaluated.
runtime=(ROOT/"game/part1_performance.rpy").read_text(encoding="utf8")
body=textwrap.dedent(runtime.split("init python:\n",1)[1].split("\nscreen iwt_part1_blueprint_display",1)[0])
store=SimpleNamespace(iwt_part1_prop="previous")
persistent=SimpleNamespace(iwt_reduced=False)
calls=[]
class Host:
    skipping=False
    rollback=False
    def is_skipping(self): return self.skipping
    def in_rollback(self): return self.rollback
    def transition(self,effect,layer=None): calls.append(("transition",effect,layer))
    def pause(self,t,hard=False): calls.append(("pause",t,hard))
renpy=Host()
assets={"sheet_w17_old":"art/old.png"}
context={"store":store,"persistent":persistent,"renpy":renpy,"iwt_part1_restore_pending":False,
         "Fade":lambda *args,**kw:("fade",args,kw),"Dissolve":lambda *args:("dissolve",args),
         "vpunch":"vertical","hpunch":"horizontal","Transform":lambda path,**kw:(path,kw),
         "At":lambda plate,trans:(plate,trans),"iwt_p1_gentle_push":"gentle_push",
         "iwt_media":assets.get}
exec(compile(body,"part1_performance.rpy","exec"),context)
perform=context["iwt_part1_perform"]
reset=context["iwt_part1_performance_reset"]
beat=context["iwt_part1_performance_beat_done"]
reset()
assert store.iwt_part1_stage_fx == ("off", 0.0) and store.iwt_part1_beat_fx == ("off", 0.0)
perform("frame","vera")
perform("scene",False,True)
assert store.iwt_part1_frame=="vera" and store.iwt_part1_motion=="push"
assert context["iwt_part1_background_display"]("approved.png")[1]=="gentle_push"
perform("effect","gold_align")
assert store.iwt_part1_effect=="gold_align"
store.iwt_part1_stage_fx=("rain",0.22)
store.iwt_part1_beat_fx=("nora_reciprocal",0.15)
beat()
assert store.iwt_part1_stage_fx==("rain",0.22) and store.iwt_part1_beat_fx==("off",0.0)
assert store.iwt_part1_effect is None and store.iwt_part1_motion=="pushed"
assert context["iwt_part1_background_display"]("approved.png")[1]["zoom"]==1.03
perform("transition","dissolve");assert calls[-1][0]=="transition" and calls[-1][2]=="screens"
perform("silence",0.5);assert calls[-1]==("pause",0.5,False)
for quiet in ("reduced","skip","rollback","restore"):
    persistent.iwt_reduced=quiet=="reduced";renpy.skipping=quiet=="skip";renpy.rollback=quiet=="rollback";context["iwt_part1_restore_pending"]=quiet=="restore"
    n=len(calls);perform("transition","vpunch");perform("silence",0.5)
    assert len(calls)==n
    perform("scene",False,True)
    assert context["iwt_part1_background_display"]("approved.png")[1]["zoom"]==1.03
persistent.iwt_reduced=False;renpy.skipping=False;renpy.rollback=False;context["iwt_part1_restore_pending"]=False
# Exact director-authorized reused plates are reframed only in these scenes.
class MatrixStub:
    def __init__(self, name, value): self.ops=[(name,value)]
    def __mul__(self, right):
        result=MatrixStub("unused",0)
        result.ops=self.ops+right.ops
        return result
for name in ("TintMatrix","BrightnessMatrix","SaturationMatrix"):
    context[name]=lambda value,n=name:MatrixStub(n,value)
display=context["iwt_part1_background_display"]
perform("scene",False,False)
for symbol,path,crop in (
    ("bg_archive_classroom_morning","art/classroom.png",(177,200,1312,738)),
    ("bg_old_attic_dusk_sun","art/stage/bg_old_attic_night_lamp.png",(272,114,1184,666)),
    ("bg_old_attic_dark_alone","art/stage/bg_old_attic_night_lamp.png",(272,0,1184,666)),
):
    store.iwt_part1_scene_symbol=symbol
    source,kwargs=display(path)
    assert source==(path,{"crop":crop})
    assert kwargs["xysize"]==(1280,720) and kwargs["fit"]=="cover"
    x,y,w,h=crop
    assert 0<=x<x+w<=1672 and 0<=y<y+h<=941 and w*9==h*16
    if symbol=="bg_archive_classroom_morning":
        assert y>182 and "matrixcolor" not in kwargs
    else:
        assert x>=272 and x+w<1500 # excludes direct lamp and kettle flame
        assert kwargs["matrixcolor"].ops[0][0]=="TintMatrix"
        delta=kwargs["matrixcolor"].ops[1][1]
        assert (delta>0)==(symbol=="bg_old_attic_dusk_sun")
    assert display("art/different-approved.png")==("art/different-approved.png",{"xysize":(1280,720),"fit":"cover"})
store.iwt_part1_scene_symbol="bg_old_attic_night_lamp"
assert display("art/stage/bg_old_attic_night_lamp.png")==("art/stage/bg_old_attic_night_lamp.png",{"xysize":(1280,720),"fit":"cover"})
print("OK exact reused plate scene crop geometry, lighting and path guards")
perform("blueprints","dual")
assert context["iwt_part1_sheet_pair"]() is None
assets["sheet_w17_new"]="art/new.png"
assert context["iwt_part1_sheet_pair"]()==("art/old.png","art/new.png")
perform("blueprints","highlight")
assert store.iwt_part1_blueprints=="highlight"
store.iwt_part1_stage_fx=("grain",0.12)
store.iwt_part1_beat_fx=("nora_reciprocal",0.15)
perform("scene",False,False)
assert context["iwt_part1_sheet_pair"]() is None
assert store.iwt_part1_stage_fx==("off",0.0) and store.iwt_part1_beat_fx==("off",0.0)
reset()
assert all(getattr(store,x) is None for x in ("iwt_part1_frame","iwt_part1_effect","iwt_part1_motion","iwt_part1_blueprints"))
assert "656 * sw / 1114.0" in runtime and "81 * sh / 300.0" in runtime
print("OK first-part typed director: exact source cue operations, no arbitrary source execution, pair-only W17, bounded motion, quiet/rollback/restore guards, no audio/image substitution.")

# When complete game registry adopts the formal pair, assert the exact bytes
# whose dimensions and old-only-window bounds were reviewed by the director.
import hashlib
import struct
catalog=(ROOT/"game/catalog.rpy").read_text(encoding="utf8")
expected={
    "sheet_w17_old":"6e77a21cf09d0094ee3e5352ca498702f113a29755bd12959fe96c06b28effe0",
    "sheet_w17_new":"0395f4391223425d2a2b91bb627e3b98f1afcf5b99f03a61cb261869093766ec",
}
registered={key:re.search(r"['\"]"+key+r"['\"]\s*:\s*['\"]([^'\"]+)['\"]",catalog) for key in expected}
if any(registered.values()):
    assert all(registered.values()), "formal W17 assets must be registered as a pair"
    for key,match in registered.items():
        raw=(ROOT/"game"/match[1]).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==expected[key], "W17 geometry must be re-reviewed if approved pixels change"
        assert raw.startswith(b"\x89PNG\r\n\x1a\n") and struct.unpack(">II",raw[16:24])==(1114,300)
    print("OK formal W17 exact approved pair bytes and dimensions")
else:
    print("SKIP physical W17 pair byte check: local registry does not yet contain adopted pair")
