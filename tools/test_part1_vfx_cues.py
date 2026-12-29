"""Semantic and fail-closed first-part VFX compiler checks; no SDK claim."""
from copy import deepcopy
import argparse
import json
from pathlib import Path
import re
from build_part1 import render as _render, quote, DIALOGUE
from dos_010 import load_opening
from part1_vfx_cues import Plan, read_config, validate_config, key
from part1_bindings import reference, read_mapping, validate, cue_rows

ROOT = Path(__file__).resolve().parents[1]

def render(*args, **kwargs):
    # Test the existing seven-mode configuration independently; completion has its own suite.
    return _render(*args, completion=None, **kwargs)

def checks(root, config_root):
    data = json.loads((root/"writing/part1-source.json").read_text(encoding="utf-8"))
    opening = load_opening(root)
    config = read_config(config_root)
    assert opening and config
    ref = reference(data, root)
    binding = validate(read_mapping(root/"writing/part1-bindings.json"), ref)
    assert len(binding) == 29
    full = render(data, binding, opening=opening, vfx=config)
    old = render(data, binding, opening=opening, vfx=None)
    plan = Plan(data,opening,config,cue_rows(data),binding)
    assert not plan.disabled and not plan.blocked_beats
    assert len(plan.stage)==4 and len(plan.beats)==4 and len(plan.continuity)==1
    # Every readable line and branch remains byte-identical, including 72 pages.
    keep = re.compile(r"^\s+(?:iwt_p1_\w+ |\$ flag_\w+ = |\S?.*\:\s*$)",re.M)
    readable = lambda s: re.findall(r"^\s+iwt_p1_\w+ (.+)$",s,re.M)
    flags = lambda s: re.findall(r"^\s+\$ flag_\w+ = .+$",s,re.M)
    menus = lambda s: re.findall(r'^        ".+":$',s,re.M)
    assert readable(full)==readable(old)
    assert flags(full)==flags(old) and len(set(re.findall(r"flag_[a-z0-9_]+",full)))==18
    assert menus(full)==menus(old)
    assert full.count("iwt_part1_perform('stage_fx',")==8
    assert full.count("iwt_part1_perform('beat_fx',")==3
    assert re.findall(r'\$ iwt_part1_text_fx\("(\w+)"\)',full)==["rise","seek","amber","amber","violet"]
    sections={c["id"]:full.split("label iwt_p1_"+c["id"]+":\n",1)[1].split("label iwt_p1_",1)[0] for c in data["chapters"]}
    p=sections["prologue_terminal_04b"]
    def page(n):
        return p.split("$ iwt_part1_opening_page = "+str(n)+"\n",1)[1].split("$ iwt_part1_opening_page = ",1)[0]
    assert page(38).index('iwt_part1_bg = "bg_old_wing_archive_hall"')<page(38).index("'stage_fx', 'grain', 0.12")
    assert "'stage_fx', 'window_light', 0.22" in page(54)
    assert "'stage_fx', 'off', 0.0" in page(53)
    assert "'stage_fx', 'off', 0.0" in page(67)
    # The off commands precede the page index switch; boundary pages keep scope.
    for n in [1,8,20,37,47,69,72]:
        assert "'stage_fx', 'grain'" not in page(n) and "'stage_fx', 'window_light'" not in page(n)
    def between(c, n1, n2):
        chapter=data["chapters"][c]
        sec=sections[chapter["id"]]
        def text(n):
            b=chapter["blocks"][n-1];t=b["text"]
            if b["kind"]=="dialogue":
                return quote(DIALOGUE.match(t)[2])
            return quote(t)
        return sec.split(text(n1),1)[1].split(text(n2),1)[0]
    ch2=sections[data["chapters"][2]["id"]]
    assert ch2.index("'stage_fx', 'rain', 0.22")<ch2.index(quote(data["chapters"][2]["blocks"][1]["text"]))
    assert "'stage_fx', 'off', 0.0" in between(2,23,38)
    ch5=sections[data["chapters"][5]["id"]]
    assert ch5.index("'stage_fx', 'paper_dust', 0.25")<ch5.index(quote(data["chapters"][5]["blocks"][1]["text"]))
    assert ch5.index("'stage_fx', 'off', 0.0")<ch5.index("'blueprints', 'dual'")
    assert ch5.index("'blueprints', 'highlight'")<ch5.index(quote(data["chapters"][5]["blocks"][14]["text"]))
    assert "'blueprints', None" in between(5,22,23)
    assert "'blueprints', None" not in between(5,15,22)
    assert "'beat_fx', 'aurelia_outward', 0.2" in between(5,27,29)
    assert '$ iwt_part1_text_fx(None)' in between(5,29,30)
    ch13=sections[data["chapters"][13]["id"]]
    assert "'beat_fx', 'nora_reciprocal', 0.15" in between(13,40,41)
    assert "'beat_fx', 'aurelia_inward', 0.22" in between(13,52,53)
    assert '$ iwt_part1_text_fx("violet")' in ch13
    assert "'stage_fx'" not in ch13
    assert "PROLOGUE END" not in p
    # Missing/wrong asset never emits an environment/beat, marked dialogue still readable.
    unbound=render(data,{},opening=opening,vfx=config)
    assert "'stage_fx'" not in unbound and "'beat_fx'" not in unbound
    assert re.findall(r'\$ iwt_part1_text_fx\("(\w+)"\)',unbound)==["rise","seek","amber","amber","violet"]
    wrong=deepcopy(binding)
    wrong[config["stage"][0]["scene"]["cueId"]]="bg_other_candidate"
    assert "'stage_fx', 'grain'" not in render(data,wrong,opening=opening,vfx=config)
    # Missing/duplicated anchors or changed stop fail closed. An author can insert
    # other prose without moving exact anchors or rewriting original branch IDs.
    def changed(i,n,fn):
        x=deepcopy(data)
        blocks=x["chapters"][i]["blocks"]
        fn(blocks,n-1)
        return render(x,binding,opening=opening,vfx=config)
    assert "'stage_fx', 'rain'" not in changed(2,38,lambda b,k:b[k].update(text=b[k]["text"]+"（修改）"))
    assert "'stage_fx', 'rain'" not in changed(2,2,lambda b,k:b.insert(k,deepcopy(b[k])))
    shifted=changed(2,2,lambda b,k:b.insert(k,{"kind":"narration","text":"補上一句測試。"}))
    assert shifted.count("'stage_fx', 'rain'")==1
    mutated=changed(5,29,lambda b,k:b[k].update(text=b[k]["text"].replace("找到呢","找到嗎")))
    assert "'beat_fx', 'aurelia_outward'" not in mutated and mutated.count('iwt_part1_text_fx("amber")')==1
    missing_close=changed(5,23,lambda b,k:b[k].update(text=b[k]["text"]+"（修改）"))
    assert "'beat_fx', 'aurelia_outward'" not in missing_close and missing_close.count('iwt_part1_text_fx("amber")')==2
    assert "'beat_fx', 'nora_reciprocal'" not in changed(13,41,lambda b,k:b[k].update(text=b[k]["text"].replace("怕什麼啊","學姊別怕")))
    # Dynamic scene context check even if an exact prose hash is found elsewhere.
    ev=key(data["chapters"][2]["id"],"narration",data["chapters"][2]["blocks"][1]["text"])
    assert not plan.start_ops(ev, "cue_00000000000000000000000000000000")
    for transform in (lambda c:c["stage"][0].update(strength=1.0),
                      lambda c:c["stage"][0].update(effect="snow"),
                      lambda c:c["stage"].append({**c["stage"][0],"id":"extra_duplicate"})):
        bad=deepcopy(config);transform(bad)
        try:validate_config(bad)
        except ValueError:pass
        else:raise AssertionError("Unsupported VFX config accepted")
    print("Part1 VFX: 4 bounded environment cues, three one-beat cues, 2 marked text colors, exact scene/asset, fail-closed edits, W17 continuity, all readable lines and 18 flags unchanged (static)")

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--config-root",type=Path,default=ROOT)
    args=p.parse_args()
    checks(args.root,args.config_root)

