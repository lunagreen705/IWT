"""Static source-to-native graph acceptance; no SDK claims."""
from pathlib import Path
import json
import re
from hashlib import sha256
from build_part1 import SOURCE, TARGET, render, menu_parts, recall_parts, VIEW, quote, ACTORS, cue_inventory, CUES

ROOT = SOURCE.parents[1]
source = json.loads(SOURCE.read_text(encoding="utf-8"))
chapters = source["chapters"]
script = TARGET.read_text(encoding="utf-8")
from part1_bindings import reference, read_mapping, validate
installed = ROOT / "writing/part1-bindings.json"
compiled = validate(read_mapping(installed), reference(source)) if installed.exists() else {}
assert script == render(source,compiled)
assert CUES.read_text(encoding="utf-8")==cue_inventory(source,compiled)
assert script.count("$ iwt_part1_stage = iwt_part1_place(")==7
assert script.count("$ iwt_part1_stage = iwt_part1_hide(")==3
assert 'iwt_part1_place(iwt_part1_stage, "mila", "center")' in script
stage_ui=(ROOT/"game/part1_ui.rpy").read_text(encoding="utf8")
assert "iwt_part1_half_body" in stage_ui and 'iwt_character_crop(actor, "base", 2)' in stage_ui
assert "iwt_part1_scene_speakers" in stage_ui and script.count("$ iwt_part1_scene_speakers = ()") == 57
assert script.count('$ iwt_part1_special_actor = "aurelia"') == 1
# Independent occurrence verification, not just generator equality:
# source direction lines all remain as comments; all readable prose/dialogue is present.
from collections import Counter
expected = Counter()
for c in chapters:
    for b in c["blocks"]:
        text=b["text"]
        if b["kind"]=="direction":
            for line in text.splitlines():
                assert "# 原演出備忘｜"+line in script
        elif c is chapters[0]:
            continue # archived 0.11 prose; explicit director-selected 0.10 overlay is checked below
        elif b["kind"]=="dialogue":
            expected[quote("「"+text.split("「",1)[1])] += 1
        elif b["kind"] not in ("menu","recall"):
            expected[quote(text)] += 1
# Exact source from the updated A-group DOS 0.10 archive; this digest pins
# all 72 visible pages, including punctuation, terminal prompts and original typo.
dos010=json.loads((ROOT / "writing/dos-010-opening.json").read_text(encoding="utf-8"))
old=dos010["pages"]
assert len(old)==72 and all(isinstance(x,str) and x for x in old)
assert sha256(json.dumps(old,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()=="bf2d3bcdfeeffa8ebb1f2307f8c61179dfc923583cb603dee50ee340f9029ce1"
legacy=script.split("label iwt_p1_prologue_terminal_04b:\n",1)[1].split("\nlabel iwt_p1_",1)[0]
page_rows=re.split(r"^    \$ iwt_part1_opening_page = ([1-9]\d*)\n",legacy,flags=re.M)
pares=list(zip(page_rows[1::2],page_rows[2::2]))
assert [(int(n),len(re.findall(r"^    iwt_p1_\w+ (.+)$",body,re.M))) for n,body in pares] == [(i,1) for i in range(1,73)]
rendered=[json.loads(re.search(r"^    iwt_p1_\w+ (.+)$",body,re.M).group(1)) for n,body in pares]
assert rendered==[json.loads(quote(t)) for t in old],"DOS 010 exact-page renderer disagrees with current approved source"
for text in old: expected[quote(text)]+=1
actual = Counter(re.findall(r"^    iwt_p1_\w+ (.+)$",script,re.M))
assert not (expected-actual), expected-actual
assert len(chapters) == 14
assert sum(len(c["blocks"]) for c in chapters) == 680
labels = re.findall(r"^label iwt_p1_(\w+):", script, re.M)
assert labels == [c["id"] for c in chapters]
assert 'Start("iwt_part1_reading")' in (ROOT/"game/menu.rpy").read_text(encoding="utf-8")
assert 'action Start()' in (ROOT/"game/menu.rpy").read_text(encoding="utf-8")
menus = [menu_parts(b["text"]) for c in chapters for b in c["blocks"] if b["kind"] == "menu"]
assert len(menus) == 9
flags = [flag for menu in menus for _,_,flag,_ in menu]
assert len(set(flags)) == 18
# Each branch text and exact original flag appear in the matching menu body.
generated_menus = re.findall(r'^    menu \(screen="iwt_part1_choices"\):\n((?:        .*\n)+)',script,re.M)
assert len(generated_menus)==9
for menu, actual in zip(menus,generated_menus):
    for _,prompt,flag,responses in menu:
        assert f"        {quote(prompt)}:\n            $ {flag} = True" in actual
        for response in responses:
            assert response in actual or any(quote(response.split("「",1)[1].join(["「",""])) in actual for _ in [0] if "「" in response), response
# Check conditional text as emitted, including every line in a response.
# The six moments occur after their source decisions and cannot set new flags.
for bad in ("elif flag_ch01_toast_w17:\nX", "if flag_missing:\nX",
            "if flag_ch01_toast_w17 or flag_ch01_doubt_w17:\nX",
            "if flag_ch01_toast_w17:\n$ flag_ch01_doubt_w17 = True"):
    try:
        recall_parts(bad, set(flags))
    except ValueError:
        pass
    else:
        raise AssertionError(bad)
recalls = []
seen_flags = set()
for i,c in enumerate(chapters):
    section = script.split("label iwt_p1_"+c["id"]+":\n",1)[1].split("\nlabel iwt_p1_",1)[0]
    native = re.findall(r'^    (if|elif) (flag_\w+(?: and flag_\w+)*):\n((?:        .*\n)+)',section,re.M)
    for block in c["blocks"]:
        if block["kind"] == "menu":
            seen_flags.update(r[2] for r in menu_parts(block["text"]))
        if block["kind"] != "recall":
            continue
        choices = []
        for j,(required,lines) in enumerate(recall_parts(block["text"],seen_flags)):
            op,condition,body = native.pop(0)
            assert op == ("elif" if j else "if") and condition == " and ".join(required)
            says = re.findall(r'^        iwt_p1_\w+ (.+)$',body,re.M)
            assert says == [quote(re.sub(r"^\S+\s+「","「",line)) for line in lines]
            choices.append(required)
        recalls.append((i,choices))
    assert not native
assert [i for i,_ in recalls] == [3,5,8,9,13,13]
assert re.findall(r'^\s*\$ iwt_part1_stains \+= \("(\w+)",\)',script,re.M) == ["orange","green","amber","red","blue"]
assert script.count("$ iwt_part1_stains = ()") == 1
for key in ("source","sourceLower"):
    doc = ROOT / "writing" / "manuscripts" / source[key]["name"]
    assert sha256(doc.read_bytes()).hexdigest() == source[key]["sha256"]
# Simulate authored static control flow for every A/B combination (512 paths).
for bits in range(512):
    state = dict.fromkeys(flags,False)
    cursor=0
    for i,c in enumerate(chapters):
        next_label = chapters[i+1]["id"] if i+1<len(chapters) else None
        section=script.split("label iwt_p1_"+c["id"]+":\n",1)[1].split("\nlabel iwt_p1_",1)[0]
        if next_label: assert f"jump iwt_p1_{next_label}" in section
        else: assert section.rstrip().endswith("return")
        for b in c["blocks"]:
            if b["kind"]=="menu":
                branch=menu_parts(b["text"])[(bits>>cursor)&1]
                state[branch[2]]=True
                cursor+=1
    assert cursor==9 and sum(state.values())==9
    hits = [[j for j,required in enumerate(options) if all(state[k] for k in required)]
            for _,options in recalls]
    assert hits == [[0 if state["flag_ch02_bun_vera"] else 1],
                    [0 if state["flag_ch01_toast_w17"] else 1],
                    [0 if state["flag_ch04_coffee_gideon"] else 1],
                    [0] if state["flag_ch01_tea_bold"] and state["flag_ch04_shield_vera"] else [],
                    [0 if state["flag_ch05_call_laurent"] else 1],
                    [0 if state["flag_ch03_promise_tea"] else 1]]
assert script.count('iwt_p1_unknown "「') == 6
end=script.split("label iwt_p1_ch13_optics_clash_and_early_notice:",1)[1]
assert end.index('$ iwt_part1_view = "01 埃斯特・魏斯"') < end.index('$ iwt_part1_view = "無旁白鏡頭"') < end.index("樓下最後一點腳步聲也消失了")
assert "因本年度外部評核期程調整" in end
cold=end.split('$ iwt_part1_view = "無旁白鏡頭"',1)[1].split('audio/attic_bolt_lock.ogg',1)[0]
assert cold.count("    iwt_p1_shot ")==5 and "iwt_p1_narrator " not in cold and "iwt_p1_aurelia " not in cold
assert "先把 04-B 的異常日誌" not in script
assert "明天放學，我要去北廊。有人在那裡等我。" in end
# No source-authored audio/image loads or unapproved paths executed.
assert not re.search(r"^\s*(?:play|show|hide|stop) ",script,re.M)
print("Part1: exact 72 DOS 010 pages, five-stain 14-section source / 680 blocks, 9 menus, 18 flags, 512 static routes and safe media fallback OK")


# Independent save namespace: a text change or bound cue cannot consume an
# earlier native save. The revision is an exact generated script fingerprint.
from copy import deepcopy
revision_line = next(line for line in script.splitlines() if line.startswith("define iwt_part1_save_revision = "))
revision = json.loads(revision_line.split(" = ",1)[1])
payload = script.replace(revision_line + "\n", "", 1)
assert revision == sha256(payload.encode("utf-8")).hexdigest()
assert 'iwt_begin("part1")' in script and 'iwt_begin("demo")' not in script
assert script.count('$ save_name = "第一部 ／ ')==14
edited=deepcopy(source)
next(b for c in edited["chapters"][1:] for b in c["blocks"] if b["kind"]=="narration")["text"] += "（測試修訂）"
changed=render(edited,compiled)
assert next(line for line in changed.splitlines() if line.startswith("define iwt_part1_save_revision = ")) != revision_line
assert next(line for line in render(json.loads(json.dumps(source,ensure_ascii=False)),compiled).splitlines() if line.startswith("define iwt_part1_save_revision = ")) == revision_line
ui=(ROOT/"game/part1_ui.rpy").read_text(encoding="utf8")
archive=(ROOT/"game/archive.rpy").read_text(encoding="utf8")
assert 'return "iwt-part1-" + iwt_part1_save_revision + "-" + suffix' in ui
assert 'FileSave(slot, slot=True' in ui and 'FileLoad(slot, slot=True)' in ui
assert 'iwt_part1_compatible(FileJson(slot, slot=True))' in ui
assert 'if not info or "iwt_part1_format" in info:' in archive
assert 'store._autosave = (mode == "story")' in archive
assert 'store.iwt_part1_restore_pending = True' in archive
assert 'key "K_F5" action iwt_part1_quicksave_action()' in ui
assert 'key "K_F9" action iwt_part1_quickload_action()' in ui
assert 'id "p1_main_load"' in (ROOT/"game/menu.rpy").read_text(encoding="utf8")
print("Part1: deterministic separate revision saves, prototype compatibility separation and safe controls checked (static)")
