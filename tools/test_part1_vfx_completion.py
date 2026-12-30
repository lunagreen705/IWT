"""Nine reviewed remaining VFX rules: source/branch/identity compiler checks."""
from pathlib import Path
from copy import deepcopy
from collections import Counter
import argparse,json,re
from build_part1 import render,quote,DIALOGUE,menu_parts
from dos_010 import load_opening
from part1_vfx_cues import read_config as read_prior
from part1_vfx_completion import Plan, read_config, validate_config, key, sha
from part1_bindings import reference, read_mapping, validate, cue_rows

ROOT=Path(__file__).resolve().parents[1]

def checks(root, configroot):
    data=json.loads((root/"writing/part1-source.json").read_text(encoding="utf-8"))
    opening=load_opening(root);prior=read_prior(root);completion=read_config(configroot)
    assert opening and prior and completion
    ref=reference(data,root);binding=validate(read_mapping(root/"writing/part1-bindings.json"),ref)
    assert len(binding)==29
    def render_it(data=data,binding=binding,completion=completion):
        return render(data,binding,opening=opening,vfx=prior,completion=completion)
    full=render_it();old=render_it(completion=None)
    readable=lambda s: re.findall(r"^\s+iwt_p1_\w+ (.+)$",s,re.M)
    flags=lambda s:re.findall(r"^\s+\$ flag_\w+ = .+$",s,re.M)
    menus=lambda s:re.findall(r'^        ".+":$',s,re.M)
    assert readable(full)==readable(old) and flags(full)==flags(old) and menus(full)==menus(old)
    assert len(set(re.findall(r"flag_[a-z0-9_]+",full)))==18
    assert full.count("$ iwt_part1_visited_echo = ()")==1
    assert full.count("$ iwt_part1_reverse_marks = ()")==1
    assert full.count("'memory_fx', 'aurelia', 'first_tea_invite'")==1
    assert full.count("'trace_fx', 'aurelia', 'first_tea_invite'")==1
    assert full.count("'beat_fx', 'nora_observe', 0.2")==1
    assert full.count("'beat_fx', 'anomaly', 0.15")==1
    assert full.count("'reverse_fx',")==5 and full.count("'reverse_mark',")==5
    assert "('stage_fx', 'snow'" not in full and "('beat_fx', 'snow'" not in full
    assert completion["snow"]["canon"] is False and completion["snow"]["scope"]=="rehearsal_only"
    assert not re.search(r"\$\s+iwt_traces\s*=",full)
    assert re.findall(r'\$ iwt_part1_text_fx\("(\w+)"\)',full)==re.findall(r'\$ iwt_part1_text_fx\("(\w+)"\)',old)
    prior_ops=lambda s:Counter(re.findall(r"\$ iwt_part1_perform\(('stage_fx', '[^']+', [^)]+|'beat_fx', '(?:aurelia_outward|aurelia_inward|nora_reciprocal)', [^)]+)\)",s))
    assert prior_ops(full)==prior_ops(old)
    plan=Plan(data,completion,cue_rows(data),binding,menu_parts)
    assert len(plan.rules)==9 and not plan.disabled

    sections={c["id"]:full.split("label iwt_p1_"+c["id"]+":\n",1)[1].split("label iwt_p1_",1)[0] for c in data["chapters"]}
    def source_quote(i,n):
        b=data["chapters"][i]["blocks"][n-1];t=b["text"]
        return quote(DIALOGUE.match(t)[2]) if b["kind"]=="dialogue" else quote(t)
    def within(i,n1,n2):
        return sections[data["chapters"][i]["id"]].split(source_quote(i,n1),1)[1].split(source_quote(i,n2),1)[0]
    assert "'beat_fx', 'nora_observe', 0.2" in within(1,2,3)
    assert "'memory_fx', 'aurelia', 'first_tea_invite'" in within(1,38,40)
    assert "'trace_fx', 'aurelia', 'first_tea_invite'" in within(5,27,28)
    assert "'blueprints', None" in within(5,26,27)
    # Existing original clock_shift only B25, then new abstract anomaly B31.
    assert "clock_shift" in sections[data["chapters"][11]["id"]].split(source_quote(11,25),1)[0]
    assert "'beat_fx', 'anomaly', 0.15" in within(11,30,31)
    assert "clock_shift" not in within(11,30,31)
    for actor,event,i,n in (
      ("aurelia","attic_tea_response",2,42),("vera","safe_to_speak",6,20),("laurent","exchange_choice",12,14)):
        s=sections[data["chapters"][i]["id"]]
        q=source_quote(i,n);before,after=s.split(q,1)
        assert "$ iwt_part1_perform('reverse_fx', '"+actor+"', '"+event+"')" in before.split("\n    iwt_p1_",1)[-1]
        assert after.index("$ iwt_part1_perform('reverse_mark', '"+actor+"', '"+event+"')")<after.index("$ iwt_part1_performance_beat_done()")
    # Each original branch's target response before/after mark remains in
    # that branch block, so both cannot become acquired on one traversal.
    s13=sections[data["chapters"][13]["id"]]
    vows=data["chapters"][13]["blocks"][61]
    for _,_,flag,res in menu_parts(vows["text"]):
        event={"flag_ch06_button_vow":"review_vow_button","flag_ch06_w17_vow":"review_vow_w17"}[flag]
        r=quote(DIALOGUE.match(res[0])[2])
        chosen=s13.split("$ "+flag+" = True",1)[1].split("            $ iwt_part1_performance_beat_done()",1)[0]
        assert chosen.index("reverse_fx', 'aurelia', '"+event+"'")<chosen.index(r)<chosen.index("reverse_mark', 'aurelia', '"+event+"'")
        other="review_vow_w17" if event=="review_vow_button" else "review_vow_button"
        assert other not in chosen

    # Missing approved background disables background-dependent cues, but
    # exact approved UI-only markers and actual heard witness stay supported.
    unbound=render_it(binding={})
    assert "'beat_fx', 'nora_observe'" not in unbound and "'trace_fx'" not in unbound
    assert "attic_tea_response" not in unbound and "review_vow_button" not in unbound
    assert "'beat_fx', 'anomaly', 0.15" in unbound
    assert "safe_to_speak" in unbound and "exchange_choice" in unbound
    wrong=deepcopy(binding);wrong[completion["rules"][0]["scene"]["cueId"]]="bg_wrong"
    assert "'beat_fx', 'nora_observe'" not in render_it(binding=wrong)
    def mutate(i,n,fn):
        d=deepcopy(data);fn(d["chapters"][i]["blocks"],n-1)
        return render_it(data=d)
    assert "'memory_fx'" not in mutate(1,38,lambda b,n:b[n].update(text=b[n]["text"].replace("違禁","溫熱")))
    assert "'trace_fx'" not in mutate(1,38,lambda b,n:b[n].update(text=b[n]["text"].replace("違禁","溫熱")))
    assert "'trace_fx'" not in mutate(5,28,lambda b,n:b.insert(n,deepcopy(b[n])))
    assert "'beat_fx', 'anomaly'" not in mutate(11,31,lambda b,n:b[n].update(text=b[n]["text"]+"（改寫）"))
    assert "attic_tea_response" not in mutate(2,41,lambda b,n:b[n].update(text=b[n]["text"]+"（改寫）"))
    assert "review_vow_button" not in mutate(13,61,lambda b,n:b[n].update(text=b[n]["text"].replace("怕什麼啊","別怕啊")))
    assert "review_vow_w17" not in mutate(13,62,lambda b,n:b[n].update(text=b[n]["text"].replace("都聽妳的","聽妳的")))
    assert "'beat_fx', 'nora_observe'" in mutate(1,3,lambda b,n:b.insert(n,{"kind":"narration","text":"補一個無關段落。"}))
    c=data["chapters"][6];b=c["blocks"][19]
    assert not plan.before(key(c["id"],b["kind"],b["text"]),"cue_00000000000000000000000000000000")
    d=deepcopy(data);d["chapters"][6]["view"]="敘事視角｜03 米拉・史坦因"
    assert "safe_to_speak" not in render_it(data=d)
    for change in (
        lambda cfg:cfg["snow"].update(canon=True),
        lambda cfg:cfg["rules"][0].update(strength=.9),
        lambda cfg:cfg["rules"][4].update(actor="mila"),
        lambda cfg:cfg["rules"][8]["anchor"].update(flag="flag_ch06_button_vow"),
    ):
        bad=deepcopy(completion);change(bad)
        try:validate_config(bad)
        except ValueError:pass
        else:raise AssertionError("非法 VFX 設定未拒絕")
    print("Part1 VFX completion: exact nine rules, prior 7 unchanged, unique witness/trace, 3 targets / branch-safe 5 marks, UI-only anomaly, no canon snow, immutable text/flags, fail closed (static)")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--config-root",type=Path,default=ROOT)
    args=p.parse_args()
    checks(args.root,args.config_root)

