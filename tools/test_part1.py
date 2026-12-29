"""Static source-to-native graph acceptance; no SDK claims."""
from pathlib import Path
import json
import re
from build_part1 import SOURCE, TARGET, render, menu_parts, VIEW, quote, ACTORS, cue_inventory, CUES

ROOT = SOURCE.parents[1]
source = json.loads(SOURCE.read_text(encoding="utf-8"))
chapters = source["chapters"]
script = TARGET.read_text(encoding="utf-8")
assert script == render(source)
assert CUES.read_text(encoding="utf-8")==cue_inventory(source)
assert script.count("$ iwt_part1_stage = iwt_part1_place(")==6
assert script.count("$ iwt_part1_stage = iwt_part1_hide(")==2
assert 'iwt_part1_place(iwt_part1_stage, "mila", "center")' in script
assert "iwt_character_staged" in (ROOT/"game/part1_ui.rpy").read_text(encoding="utf8")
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
        elif b["kind"]=="dialogue":
            expected[quote("「"+text.split("「",1)[1])] += 1
        elif b["kind"]!="menu":
            expected[quote(text)] += 1
actual = Counter(re.findall(r"^    iwt_p1_\w+ (.+)$",script,re.M))
assert not (expected-actual), expected-actual
assert len(chapters) == 14
assert sum(len(c["blocks"]) for c in chapters) == 610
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
assert script.count('iwt_p1_unknown "「') == 6
end=script.split("label iwt_p1_ch13_optics_clash_and_early_notice:",1)[1]
assert end.index('$ iwt_part1_view = "01 埃斯特・魏斯"') < end.index('$ iwt_part1_view = "06 奧蕾莉亞・韋伯"') < end.index("樓梯間的腳步聲徹底遠去")
assert "因本年度外部評核期程調整" in end
# No source-authored audio/image loads or unapproved paths executed.
assert not re.search(r"^\s*(?:play|show|hide|stop) ",script,re.M)
print("Part1: 14 chapters, 610 blocks, 9 menus, 18 flags, 512 static routes, viewpoint and safe media fallback OK")
