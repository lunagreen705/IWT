"""Offline Part 1 B60/B63 stage adapter contracts; the actual renderer also has native QA."""
import ast
import math
import textwrap
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
original = (ROOT / "tools/directed_runtime.rpy").read_text(encoding="utf8")
formal = (ROOT / "game/part1_stage_fx.rpy").read_text(encoding="utf8")
# No divergent geometry, palettes, seed algorithm or update cadence.
original_geometry = original[original.index("    def iwt_fx_rand(n):"):original.index("    class IwtDirectedFx")]
formal_geometry = formal[formal.index("    def iwt_p1_fx_rand(n):"):formal.index("    # Part 1's formal allowlist")]
assert formal_geometry == original_geometry.replace("iwt_fx_", "iwt_p1_fx_")
old = {"iwt_fx_math": math}
exec(compile(textwrap.dedent(original_geometry), "directed-geometry", "exec"), old)

class Canvas:
    def __init__(self):
        self.ops = []
    def line(self, *args):
        self.ops.append(("line", *args))
    def circle(self, *args):
        self.ops.append(("circle", *args))
    def rect(self, *args):
        self.ops.append(("rect", *args))

class Render:
    def __init__(self, w, h):
        self.size = w,h
        self.pen = Canvas()
    def canvas(self):
        return self.pen
    def subsurface(self, bounds):
        assert bounds[1] >= 101 and bounds[1]+bounds[3] <= 720
        return SimpleNamespace(bounds=bounds, ops=self.pen.ops)

class Host:
    class Displayable:
        def __init__(self, **kwargs):
            pass
    Render = Render
    delays = []
    skipping = False
    rollback = False
    loaded = True
    time = 100.0
    @classmethod
    def redraw(cls, obj, delay):
        cls.delays.append(delay)
    @classmethod
    def is_skipping(cls):
        return cls.skipping
    @classmethod
    def in_rollback(cls):
        return cls.rollback
    @classmethod
    def loadable(cls, path):
        return cls.loaded
    @classmethod
    def get_game_runtime(cls):
        return cls.time

store = SimpleNamespace(iwt_part1_scene_symbol=None, iwt_part1_bg=None,
                        iwt_part1_stage_fx=("off",0.0), iwt_part1_beat_fx=("off",0.0),
                        iwt_part1_stage_fx_epoch=0., iwt_part1_beat_fx_epoch=0.,
                        iwt_part1_stage_fx_restored=False, iwt_part1_blueprints=None,
                        iwt_part1_effect=None, iwt_part1_dos=False,
                        iwt_part1_opening_page=0, iwt_part1_text_fx_kind=None)
persistent = SimpleNamespace(iwt_reduced=False)
catalog = {}
context = {"store": store, "renpy": Host, "iwt_catalog": catalog,
           "iwt_part1_motion_quiet": lambda: persistent.iwt_reduced or Host.skipping or Host.rollback,
           "persistent": persistent, "iwt_part1_restore_pending": False}
exec(compile(textwrap.dedent(formal.split("init python:\n", 1)[1].split("\nscreen ",1)[0]), "part1-stage-fx", "exec"), context)
setfx = context["iwt_part1_set_stage_fx"]
visible = context["iwt_part1_stage_fx_visible"]
effective = context["iwt_part1_effective_stage_fx"]
bottom = context["iwt_part1_stage_fx_bottom"]
phase = context["iwt_part1_stage_fx_phase"]
quiet = context["iwt_part1_stage_fx_quiet"]
clipped = context["iwt_part1_stage_fx_clip_ops"]
scenes = context["iwt_part1_stage_fx_scenes"]
stage_limits = context["iwt_part1_ambient_fx_limits"]
beat_limits = context["iwt_part1_beat_fx_limits"]
strengths = {"rain": .22, "grain": .12, "window_light": .22, "paper_dust": .25,
             "aurelia_outward": .20, "nora_reciprocal": .15, "aurelia_inward": .22}

def scene(mode):
    symbol, asset, path = scenes[mode]
    store.iwt_part1_scene_symbol = symbol
    store.iwt_part1_bg = asset
    catalog[asset] = path
    return path

for mode, strength in strengths.items():
    # Same B60/B63 stock geometry and opacity, at original integer samples.
    for t in (0,.01,.13,.25,.7,2,180.125):
        count = old["iwt_fx_count"](mode,strength)
        p = old["iwt_fx_seeds"](count)
        assert context["iwt_p1_fx_count"](mode,strength) == count
        assert context["iwt_p1_fx_primitives"](mode,p,t) == old["iwt_fx_primitives"](mode,p,t)
        assert context["iwt_p1_fx_alpha"](mode,strength) == old["iwt_fx_alpha"](mode,strength)
        assert context["iwt_p1_fx_tick"](mode,t,False) == old["iwt_fx_tick"](mode,t,False)
        assert context["iwt_p1_fx_delay"](mode,t,False,count) == old["iwt_fx_delay"](mode,t,False,count)
    channel = "beat_fx" if mode in beat_limits else "stage_fx"
    path = scene(mode)
    assert setfx(channel,mode,strength)
    assert effective() == (mode,strength) and visible(356,background=path)
    assert phase(mode)==0
    Host.time += 1.0
    assert phase(mode)==1.0
    assert setfx(channel,mode,strength) and phase(mode)==1.0  # no duplicate cue restart
    assert not visible(356,background="art/unapproved.png")
    assert not visible(356,art_only=True)
    for value in ("dual","highlight"):
        store.iwt_part1_blueprints=value
        assert not visible(356)
    store.iwt_part1_blueprints=None
    store.iwt_part1_effect="gold_align"
    assert not visible(356)
    store.iwt_part1_effect=None
    store.iwt_part1_dos=True
    assert not visible(356)
    store.iwt_part1_dos=False
    Host.loaded=False
    assert not visible(356)
    Host.loaded=True
    Host.skipping=True
    assert not visible(356)
    Host.skipping=False
    store.iwt_part1_scene_symbol="bg_unapproved_future_scene"
    assert not visible(356)
    assert not setfx(channel,mode,strength)
    assert effective()==("off",0.0)
    scene(mode)
    assert not setfx(channel,mode,2.0)
    assert not setfx(channel,mode,float("nan"))
    assert not setfx(channel,mode,True)
    assert effective()==("off",0.0)
    assert not setfx(channel,"snow",.2)
    # Pure geometry always stays a single operation; renderer's real crop
    # protects both 356px normal and 304px large text dialogue plates.
    fx=context["IwtPart1StageFx"](mode,strength,304)
    frame=fx.render(1280,720,.3,.3)
    assert frame.bounds[0]==0 and frame.bounds[2]==1280 and frame.bounds[3]==203
    assert frame.bounds[1]==101+(22 if mode in beat_limits else 0)
    if mode in beat_limits:
        assert old["iwt_fx_alpha"](mode,strength)<=.12
    persistent.iwt_reduced=True
    Host.delays.clear()
    first=fx.render(1280,720,5,5).ops
    second=fx.render(1280,720,20,20).ops
    assert first==second and not Host.delays and quiet()
    persistent.iwt_reduced=False
    store.iwt_part1_stage_fx_restored=True
    assert quiet() and phase(mode)==0
    store.iwt_part1_stage_fx_restored=False

# Preserve original opacity and avoid any rainfall on the interior: only
# complete B60 strokes inside the reviewed circular attic window survive.
count=old["iwt_fx_count"]("rain",.22)
for t in [i/24 for i in range(240)]:
    raw=old["iwt_fx_primitives"]("rain",old["iwt_fx_seeds"](count),t)
    ops=clipped("rain",raw)
    stock_shapes={(k,c,b[0]-a[0],b[1]-a[1],w) for k,c,a,b,w in raw}
    assert len(ops)<=len(raw)
    assert all((k,c,b[0]-a[0],b[1]-a[1],w) in stock_shapes for k,c,a,b,w in ops)
    assert all(((end[0]-1120)/112.)**2+((end[1]-134)/112.)**2<=1.0
               for op in ops for end in (op[2],op[3]))
static_rain=clipped("rain",old["iwt_fx_primitives"]("rain",old["iwt_fx_seeds"](count),0))
assert 3<=sum(max(op[2][1],op[3][1])>=101 for op in static_rain)<=6, "static rain should show restrained window-local streaks"
light=old["iwt_fx_primitives"]("window_light",old["iwt_fx_seeds"](1),0)
assert clipped("window_light",light)==tuple((k,c,(a[0]-480,a[1]),(b[0]-480,b[1]),w) for k,c,a,b,w in light)
assert stage_limits == {"rain":.40,"paper_dust":.55,"window_light":.60,"grain":.30,"snow":.35}
assert beat_limits == {"aurelia_outward":.35,"nora_reciprocal":.30,"aurelia_inward":.35,"anomaly":.25,"trace_echo":.50,"nora_observe":.35,"nora_reverse":.30}

# The opening is never tinted by a character or covered by a stage effect.
scene("grain")
assert setfx("stage_fx","grain",.12)
store.iwt_part1_opening_page=38
assert visible(356,opening=True) and bottom(356,True)==196
store.iwt_part1_opening_page=47
for fx in ("rise","seek"):
    store.iwt_part1_text_fx_kind=fx
    assert not visible(356,opening=True)
store.iwt_part1_text_fx_kind=None
assert setfx("stage_fx","off",0)
assert effective()==("off",0.0)
# Beat takes precedence, then scene atmosphere resumes.
scene("paper_dust")
assert setfx("stage_fx","paper_dust",.25)
assert setfx("beat_fx","aurelia_outward",.20)
assert effective()==("aurelia_outward",.20)
assert setfx("beat_fx","off",0)
assert effective()==("paper_dust",.25)
assert setfx("stage_fx","off",0)
assert not visible(356)
store.iwt_part1_stage_fx=(["bad"],.3)
assert effective()==("off",0.0)

# Confirm command/reset/layer contract in actual production files. Native
# suite covers screen widgets, real render, dialogue and rollback/save/load.
performance=(ROOT/"game/part1_performance.rpy").read_text(encoding="utf8")
ui=(ROOT/"game/part1_ui.rpy").read_text(encoding="utf8")
dos=(ROOT/"game/part1_dos.rpy").read_text(encoding="utf8")
assert "elif kind in (\"stage_fx\", \"beat_fx\"):" in performance
assert performance.count('store.iwt_part1_stage_fx = ("off", 0.0)')==2
assert performance.count('store.iwt_part1_beat_fx = ("off", 0.0)')==3
assert "store.iwt_part1_stage_fx_restored = True" in ui
assert 'id "p1_stage_fx" pos (0, 101)' in ui
assert ui.index('id "p1_stage_fx"') < ui.index("for actor, position in cast:",ui.index("screen iwt_part1_stage_layer"))
assert '"violet": "#C387FF"' in dos and 'id "p1_dos_violet_border"' in ui
assert "iwt_logic_traces" not in formal and "iwt_logic_flags" not in formal
print("Part1 B60/B63: byte-identical original geometry, 7 reviewed modes, scene/path/opacity guards, single ambient/beat, window-local rain, protected text crop, reduced/restore and reset contract (static)")

# Additional formal and lab modes. The prior seven-mode geometry, crop,
# approval and timing checks above remain intact.
store.iwt_part1_visited_echo=()
store.iwt_part1_reverse_marks=()
store.iwt_part1_reverse_target=None
store.iwt_part1_reverse_event=None
store.iwt_part1_trace_targets=()
store.iwt_traces=()
store.iwt_part1_scene_speakers=()
store.iwt_part1_view="01 埃斯特・魏斯"
store.iwt_part1_title="第1章 錯誤代碼"
store.iwt_part1_scene_symbol="cg_ch01_aurelia_catch"
store.iwt_part1_bg=None
record=context["iwt_part1_record_memory"]
trace=context["iwt_part1_trace_memory"]
reverse=context["iwt_part1_reverse_fx"]
record_reverse=context["iwt_part1_record_reverse"]
reverse_visible=context["iwt_part1_reverse_ui_visible"]
# Not before identity was encountered; then retain exact witnessed invitation
# once, without creating a prototype colour trace.
assert not record("aurelia","first_tea_invite")
store.iwt_part1_scene_speakers=("aurelia",)
assert not record("aurelia","fabricated")
assert record("aurelia","first_tea_invite") and record("aurelia","first_tea_invite")
assert store.iwt_part1_visited_echo==(("aurelia","first_tea_invite"),) and store.iwt_traces==()
path=scene("trace_echo")
store.iwt_part1_title="第5章 雨後閣樓"
assert not setfx("beat_fx","trace_echo",.30)  # ordinary acquired trace absent
witness=store.iwt_part1_visited_echo
store.iwt_part1_visited_echo=()
assert not trace("aurelia","first_tea_invite")
store.iwt_part1_visited_echo=witness
assert not trace("vera","first_tea_invite")
assert trace("aurelia","first_tea_invite") and effective()==("trace_echo",.30)
assert store.iwt_part1_trace_targets==("aurelia",) and store.iwt_traces==() and visible(356,background=path)
assert setfx("beat_fx","off",0) and store.iwt_part1_trace_targets==()
assert store.iwt_part1_visited_echo==witness
# All approved reverse events are exact, one-beat visible evidence, no
# permanent trace or inferred affection. UI-only scenes remain image-free.
events=context["iwt_part1_reverse_events"]
for (actor,event),(chapter,symbol,view,asset,path) in events.items():
    store.iwt_part1_title=chapter+" 著者原稿"
    store.iwt_part1_scene_symbol=symbol
    store.iwt_part1_view=view+" POV"
    store.iwt_part1_bg=asset
    if path:
        catalog[asset]=path
    store.iwt_part1_scene_speakers=() if actor=="aurelia" else (actor,)
    if actor=="aurelia":
        assert not reverse(actor,event)
        store.iwt_part1_scene_speakers=("aurelia",)
    store.flag_ch06_button_vow=False
    store.flag_ch06_w17_vow=False
    if event in ("review_vow_button","review_vow_w17"):
        assert not reverse(actor,event)
        store.flag_ch06_button_vow=event=="review_vow_w17"  # wrong branch
        store.flag_ch06_w17_vow=event=="review_vow_button"
        assert not reverse(actor,event)
        store.flag_ch06_button_vow=True
        store.flag_ch06_w17_vow=True
        assert not reverse(actor,event)  # ambiguous corrupted branch context
        store.flag_ch06_button_vow=event=="review_vow_button"
        store.flag_ch06_w17_vow=event=="review_vow_w17"
    assert not reverse(actor,"wrong_event")
    assert reverse(actor,event)
    assert effective()==("nora_reverse",.18) and reverse_visible()
    assert store.iwt_part1_reverse_target==actor and store.iwt_part1_reverse_event==event
    assert bool(visible(356))==bool(path)
    assert not record_reverse(actor,"wrong_event")
    assert (actor,event) not in store.iwt_part1_reverse_marks
    assert record_reverse(actor,event) and record_reverse(actor,event)
    assert store.iwt_part1_reverse_marks.count((actor,event))==1
    assert store.iwt_traces==()
    assert setfx("beat_fx","off",0) and not reverse_visible()
    assert store.iwt_part1_reverse_target is None and (actor,event) in store.iwt_part1_reverse_marks
# Later unrelated scene cannot show a retained mark or snow.
assert not visible(356)
assert not setfx("stage_fx","snow",.30)
# Only the approved abstract anomaly lives in a known dark scene; it does
# not report an approved background stage effect.
store.iwt_part1_title="第11章 七秒"
store.iwt_part1_scene_symbol="bg_courtyard_greenhouse_afternoon"
store.iwt_part1_view="01 埃斯特"
store.iwt_part1_bg=None
assert setfx("beat_fx","anomaly",.15)
assert context["iwt_part1_anomaly_ui_visible"]() and not visible(356)
assert setfx("beat_fx","off",0)
# Observation exact approved door, not inferred from actor identity.
scene("nora_observe")
store.iwt_part1_title="第1章 錯誤代碼"
assert setfx("beat_fx","nora_observe",.20) and visible(356)
assert setfx("beat_fx","off",0)

# Every stock study mode uses original geometry. Reverse composition keeps
# the target's exact existing colour glyph with an open cold-white B63 path.
modes=context["iwt_part1_study_modes"]
assert len(modes)==12 and {m for m,_,_ in modes}=={"rain","snow","grain","anomaly","paper_dust","window_light","trace_echo","nora_observe","nora_reciprocal","aurelia_outward","aurelia_inward","nora_reverse"}
study_visible=context["iwt_part1_study_visible"]
assert study_visible("snow",(),"aurelia") and not study_visible("trace_echo",(),"aurelia")
assert study_visible("trace_echo",("aurelia",),"aurelia") and not study_visible("trace_echo",("unknown",),"aurelia")
assert not study_visible("nora_reverse",(),"unknown")
for actor in context["iwt_part1_fx_actor_codes"]:
    stock=context["iwt_part1_target_glyph"](actor,0)
    overlay=context["iwt_part1_reverse_ops"](actor,0)
    assert stock and overlay[:len(stock)]==stock and all(op[1]=="#e6e4db" for op in overlay[len(stock):])
    for panel_top in (304,356):
        repositioned=context["iwt_part1_fit_actor_ops"](overlay,panel_top)
        _,y0,_,y1=context["iwt_part1_ops_bounds"](repositioned)
        assert y0>=101 and y1<panel_top
    badge=context["IwtPart1ReverseBadge"](actor).render(72,34,0,0)
    assert badge.pen.ops
amber=context["iwt_part1_target_glyph"]("aurelia",0,"aurelia_orange")
violet=context["iwt_part1_target_glyph"]("aurelia",0,"aurelia_deep")
assert amber and violet and all(op[1]=="#ff943e" for op in amber) and all(op[1]=="#c387ff" for op in violet)
# Explicit sample selections are isolated, not the actual save data.
before=(store.iwt_traces,store.iwt_part1_visited_echo,store.iwt_part1_reverse_marks)
for mode,_,strength in modes:
    sample=context["IwtPart1StageFx"](mode,strength,636,trace_targets=("aurelia",),target="aurelia",preview=True,study_motion=False)
    Host.delays.clear()
    a=sample.render(1280,720,0,0); b=sample.render(1280,720,12,12)
    assert a.ops and a.ops==b.ops and not Host.delays
assert before==(store.iwt_traces,store.iwt_part1_visited_echo,store.iwt_part1_reverse_marks)
assert 'screen iwt_part1_vfx_study():' in formal
assert 'default study_traces = ()' in formal and 'id "p1_vfx_preview"' in formal
assert 'id "p1_reverse_target_mark"' in ui and 'id "p1_anomaly_ui"' in ui
menu=(ROOT/"game/menu.rpy").read_text(encoding="utf8")
assert 'id "p1_vfx_study"' in menu and 'ShowMenu("iwt_part1_vfx_study")' in menu
print("All VFX: witnessed trace recall, exact reverse response evidence and POV-only identities, preserved original palette, abstract anomaly, observation and isolated 12-mode native study (static)")

assert 'default study_contrast = True' in formal and 'id "p1_vfx_contrast"' in formal
assert '高對比只展示原幾何，不代表正式透明度。' in formal

# Ch5 witnessed first invitation was warm orange. No premature violet
# revelation; the isolated lab still shows the original full dual sample.
ops=context["iwt_part1_stage_fx_ops"]
formal_echo=ops("trace_echo",(),0,356,("aurelia",),frame="aurelia_orange")
lab_echo=ops("trace_echo",(),0,636,("aurelia",),preview=True,frame="aurelia_orange")
assert formal_echo and {op[1] for op in formal_echo}=={"#ff943e"}
assert {op[1] for op in lab_echo}=={"#ff943e","#c387ff"}
