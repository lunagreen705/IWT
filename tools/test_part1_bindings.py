"""Cue reference, stable identities, strict approval and generated integration."""
import base64
import copy
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from build_part1 import SOURCE, render, cue_inventory
from build_part1_bindings import TARGET, render_ref
from part1_bindings import ROOT, reference, empty, validate, cue_rows, read_mapping, PAIR_PROP_CUES, PAIR_ASSETS, classify

data=json.loads(SOURCE.read_text(encoding="utf8"))
ref=reference(data)
assert len(ref["rows"])==232
assert TARGET.read_text(encoding="utf8")==render_ref(ref)
assert len(ref["assets"])>=1
assert all(a["id"] != "unregistered_test_asset" for a in ref["assets"])
pair_rows=[r for r in ref["rows"] if any(r["text"].startswith("show "+name+" ") for name in PAIR_PROP_CUES)]
assert len(pair_rows)==2 and all(r["kind"] is None for r in pair_rows)
assert not PAIR_ASSETS & {a["id"] for a in ref["assets"]}
assert classify("show prop_w17_dual_blueprints at center with dissolve") is None
assert classify("show prop_w17_highlighted at center with dissolve") is None
assert classify("show prop_copper_capsule at center with dissolve") == "prop"
for row in pair_rows:
    blocked=empty(ref);blocked["bindings"][row["id"]]="bg_classroom"
    try:validate(blocked,ref,verify_files=False)
    except ValueError:pass
    else:raise AssertionError("single-image binding accepted at dedicated W-17 cue")
# Reject even a registered prop asset assigned to either dedicated scene and
# hide approved pair asset IDs from generic prop selection (checked with fixture below).
# Prose revisions do not alter cue identities; direction changes do.
changed=copy.deepcopy(data)
changed["chapters"][0]["blocks"].insert(0,{"kind":"narration","text":"測試非方向文字"})
assert reference(changed)["sourceRevision"]==ref["sourceRevision"]
assert [r["id"] for r in cue_rows(changed)]==[r["id"] for r in ref["rows"]]
raw=next(b for b in changed["chapters"][0]["blocks"] if b["kind"]=="direction")
raw["text"]+="\n# 新演出"
assert reference(changed)["sourceRevision"]!=ref["sourceRevision"]
bg=next(r for r in ref["rows"] if r["kind"]=="background")
mapping=empty(ref);mapping["bindings"][bg["id"]]="bg_classroom"
assert validate(mapping,ref,verify_files=False)==mapping["bindings"]
result=render(data,mapping["bindings"])
assert '$ iwt_part1_bg = "bg_classroom"' in result
assert "scene bg_dos_terminal_black" not in result.replace("# 原演出備忘｜scene bg_dos_terminal_black","")
assert result.count('$ iwt_part1_bg = "bg_classroom"')==1
assert "已接入核准素材｜bg_classroom" in cue_inventory(data,mapping["bindings"])
assert "已接入聲道停止" in cue_inventory(data,mapping["bindings"])
baseline=render(data)
assert '$ iwt_part1_bg = "bg_classroom"' not in baseline
for edit in [lambda x:x["bindings"].__setitem__(bg["id"],"unregistered_test_asset"),lambda x:x["bindings"].__setitem__("bad","bg_classroom"),lambda x:x.__setitem__("version",2),lambda x:x.__setitem__("sourceRevision","wrong"),lambda x:x.__setitem__("catalogRevision","wrong"),lambda x:x["bindings"].__setitem__(next(r["id"] for r in ref["rows"] if r["kind"]=="sound"),"bg_classroom")]:
    bad=copy.deepcopy(mapping);edit(bad)
    try: validate(bad,ref,verify_files=False)
    except ValueError: pass
    else: raise AssertionError(bad)

# Synthetic approved fixture: ambient and one-shot route semantics, plus
# tamper/missing-file refusal without introducing any real art/sound.
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    (root/"game/art").mkdir(parents=True)
    (root/"game/audio").mkdir()
    (root/"docs").mkdir()
    ids={"bg_test":"art/test.png","amb_test":"audio/a.wav","sfx_test":"audio/b.wav","prop_test":"art/prop.png","sheet_w17_old":"art/sheets/old.png","sheet_w17_new":"art/sheets/new.png"}
    (root/"game/catalog.rpy").write_text("init -3 python:\n    iwt_catalog = "+repr(ids)+"\n",encoding="utf8")
    with (root/"docs/assets.csv").open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f);w.writerow(["id","類別","審核","使用","路徑","規格","場景或事件","備註"])
        for aid,cat in zip(ids,("背景","環境音","音效","道具","道具","道具")):
            w.writerow([aid,cat,"已完成","引擎","game/"+ids[aid],"fixture","fixture",""])
    png=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgaPj/HwAEggJ/59habAAAAABJRU5ErkJggg==")
    for aid,path in ids.items():
        (root/"game"/path).parent.mkdir(parents=True,exist_ok=True)
        (root/"game"/path).write_bytes(png if path.endswith(".png") else b"RIFF\x00\x00\x00\x00WAVEfmt ")
    fixture=reference(data,root)
    assert not PAIR_ASSETS & {a["id"] for a in fixture["assets"]}
    generic_prop=next(r for r in fixture["rows"] if r["kind"]=="prop")
    for row in pair_rows:
        blocked=empty(fixture);blocked["bindings"][row["id"]]="prop_test"
        try:validate(blocked,fixture,root)
        except ValueError:pass
        else:raise AssertionError("any single prop incorrectly accepted for pair")
    for aid in PAIR_ASSETS:
        blocked=empty(fixture);blocked["bindings"][generic_prop["id"]]=aid
        try:validate(blocked,fixture,root)
        except ValueError:pass
        else:raise AssertionError("dedicated pair asset incorrectly included in generic binding")
    m=empty(fixture)
    for kind,aid in [("background","bg_test"),("ambient","amb_test"),("sound","sfx_test"),("prop","prop_test")]:
        r=next(r for r in fixture["rows"] if r["kind"]==kind)
        m["bindings"][r["id"]]=aid
    compiled=validate(m,fixture,root)
    text=render(data,compiled)
    assert '$ iwt_part1_audio("ambient", "amb_test", 1.5)' in text
    assert '$ iwt_part1_audio("sound", "sfx_test", 0.0)' in text
    assert '$ iwt_part1_prop = "prop_test"' in text
    assert '$ iwt_part1_audio_stop("ambient", 0.6)' in text
    (root/"game/audio/a.wav").write_bytes(b"bad")
    try: validate(m,fixture,root)
    except ValueError as e: assert "檔頭" in str(e)
    else: raise AssertionError("wrong media header allowed")
    (root/"game/audio/a.wav").unlink()
    try: validate(m,fixture,root)
    except ValueError as e: assert "缺檔" in str(e)
    else: raise AssertionError("missing media allowed")
    duplicate=root/"bad.json";duplicate.write_text('{"version":1,"version":2}')
    try: read_mapping(duplicate)
    except ValueError: pass
    else: raise AssertionError("duplicate JSON key accepted")
print("OK exact cue identity, approved assets, stale/invalid/unsafe mapping rejection, generated scene/prop/audio fallback.")

# Exercise the user's actual CLI on a copy, never install a synthetic map in
# the live project. A stale map must leave source and outputs untouched.
import shutil
with tempfile.TemporaryDirectory() as directory:
    temp=Path(directory)
    # Copy only the exact tool and data closure; never copy the full art
    # warehouse, editor fixture archive, or production audio for a unit test.
    shutil.copytree(ROOT/"writing/manuscripts",temp/"writing/manuscripts")
    for name in ("tools/build_part1.py","tools/dos_010.py","writing/dos-010-opening.json","tools/part1_vfx_cues.py","writing/part1-vfx-cues.json","tools/part1_vfx_completion.py","writing/part1-vfx-completion.json","tools/part1_bindings.py","tools/build_part1_bindings.py","tools/part1_performance.py","tools/test_part1.py",
                 "game/catalog.rpy","game/menu.rpy","game/part1_ui.rpy","game/archive.rpy","docs/assets.csv","writing/part1-source.json"):
        dest=temp/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/name,dest)
    # Test current registered classroom binding using synthetic image bytes.
    (temp/"game/art").mkdir(exist_ok=True)
    (temp/"game/art/classroom.png").write_bytes(png)
    m=empty(reference(data,temp));m["bindings"][bg["id"]]="bg_classroom"
    export=temp/"export.json";export.write_text(json.dumps(m),encoding="utf8")
    run=lambda *args:subprocess.run([sys.executable,*args],cwd=temp,check=True,capture_output=True)
    run("tools/build_part1_bindings.py","--mapping","export.json")
    run("tools/build_part1.py","--apply-bindings","export.json")
    run("tools/build_part1.py","--check")
    run("tools/test_part1.py")
    script_before=(temp/"game/part1_reading.rpy").read_bytes()
    installed_before=(temp/"writing/part1-bindings.json").read_bytes()
    m["sourceRevision"]="stale";export.write_text(json.dumps(m),encoding="utf8")
    bad=subprocess.run([sys.executable,"tools/build_part1.py","--apply-bindings","export.json"],cwd=temp,capture_output=True)
    assert bad.returncode!=0
    assert script_before==(temp/"game/part1_reading.rpy").read_bytes()
    assert installed_before==(temp/"writing/part1-bindings.json").read_bytes()
print("OK actual validate/apply/check CLI and stale transaction refusal (isolated fixture).")

# Catalog-only migration must keep every original cue and asset ID, not
# silently remove mappings or substitute changed media. Exercise actual CLI.
from part1_bindings import witness_mapping, migrate_catalog
with tempfile.TemporaryDirectory() as directory:
    temp=Path(directory)
    for name in ("tools/build_part1.py","tools/dos_010.py","writing/dos-010-opening.json","tools/part1_vfx_cues.py","writing/part1-vfx-cues.json","tools/part1_vfx_completion.py","writing/part1-vfx-completion.json","tools/part1_bindings.py","tools/build_part1_bindings.py","tools/part1_performance.py",
                 "game/catalog.rpy","docs/assets.csv","writing/part1-source.json"):
        dest=temp/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,dest)
    (temp/"game/art").mkdir(exist_ok=True)
    target=temp/"game/art/classroom.png";target.write_bytes(png)
    old_ref=reference(data,temp)
    old=empty(old_ref);old["bindings"][bg["id"]]="bg_classroom"
    source=temp/"old-v1.json";source.write_text(json.dumps(old),encoding="utf8")
    run=lambda *args:subprocess.run([sys.executable,*args],cwd=temp,capture_output=True,check=True)
    run("tools/build_part1_bindings.py","--witness","old-v1.json","--output","witnessed.json")
    witnessed=read_mapping(temp/"witnessed.json")
    assert witnessed["version"]==2
    assert witnessed["assetWitnesses"]["bg_classroom"]["sha256"]==__import__("hashlib").sha256(png).hexdigest()
    assert validate(witnessed,old_ref,temp)==old["bindings"]
    # New unrelated approved entry, all selected old files remain intact.
    f=temp/"game/catalog.rpy";f.write_text(f.read_text(encoding="utf8").replace("iwt_catalog = {","iwt_catalog = {\n        'bg_new_fixture': 'art/new.png',",1),encoding="utf8")
    f=temp/"docs/assets.csv"
    with f.open("a",encoding="utf8",newline="") as stream:
        csv.writer(stream).writerow(["bg_new_fixture","背景","已完成","引擎","game/art/new.png","fixture","fixture",""])
    (temp/"game/art/new.png").write_bytes(png)
    current=reference(data,temp)
    assert current["catalogRevision"]!=old_ref["catalogRevision"]
    assert current["sourceRevision"]==old_ref["sourceRevision"]
    run("tools/build_part1_bindings.py","--migrate","witnessed.json","--output","migrated.json")
    current_map=read_mapping(temp/"migrated.json")
    assert current_map["bindings"]==old["bindings"]
    assert current_map["assetWitnesses"]==witnessed["assetWitnesses"]
    assert current_map["catalogRevision"]==current["catalogRevision"]
    run("tools/build_part1_bindings.py","--mapping","migrated.json")
    # Reject v1 without prior witness, changed cue revision, missing asset,
    # changed approved path and kind, same path but different bytes.
    def fail(fn):
        try:fn()
        except ValueError:return
        raise AssertionError("unsafe migration accepted")
    fail(lambda:migrate_catalog(old,current,temp))
    x=copy.deepcopy(current);x["sourceRevision"]="other"
    fail(lambda:migrate_catalog(witnessed,x,temp))
    x=copy.deepcopy(current);x["assets"]=[a for a in x["assets"] if a["id"]!="bg_classroom"]
    fail(lambda:migrate_catalog(witnessed,x,temp))
    x=copy.deepcopy(current);next(a for a in x["assets"] if a["id"]=="bg_classroom")["path"]="art/new.png"
    fail(lambda:migrate_catalog(witnessed,x,temp))
    x=copy.deepcopy(current);next(a for a in x["assets"] if a["id"]=="bg_classroom")["kind"]="prop"
    fail(lambda:migrate_catalog(witnessed,x,temp))
    target.write_bytes(png+b"changed")
    fail(lambda:migrate_catalog(witnessed,current,temp))
    fail(lambda:validate(current_map,current,temp))
    bad=subprocess.run([sys.executable,"tools/build_part1_bindings.py","--migrate","witnessed.json","--output","must-not-exist.json"],cwd=temp,capture_output=True)
    assert bad.returncode!=0 and not (temp/"must-not-exist.json").exists()
    assert read_mapping(temp/"witnessed.json")==witnessed
print("OK reviewed v2 catalog migration: full route preservation, real SHA256/path/type/approval and changed-media rejection.")
