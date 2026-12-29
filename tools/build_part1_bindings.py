"""Refresh the offline GUI's reference or validate an exported mapping."""
from pathlib import Path
import argparse
import json
from part1_bindings import ROOT, reference, read_mapping, validate, canonical, witness_mapping, migrate_catalog

SOURCE=ROOT/"writing/part1-source.json"
TARGET=ROOT/"editor/part1-cue-reference.js"


def render_ref(ref):
    # Plain file:// script; escape script-breaking text without interpreting it.
    return "window.IWT_PART1_CUES = "+canonical(ref).replace("<","\\u003c").replace(">","\\u003e")+";\n"


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--check",action="store_true")
    group=ap.add_mutually_exclusive_group()
    group.add_argument("--mapping",type=Path)
    group.add_argument("--witness",type=Path,help="upgrade exact-current map to v2 file witnesses")
    group.add_argument("--migrate",type=Path,help="prepare catalog-only migration candidate")
    ap.add_argument("--output",type=Path,help="new JSON path, never overwrites input")
    a=ap.parse_args()
    ref=reference(json.loads(SOURCE.read_text(encoding="utf-8")))
    if a.witness or a.migrate:
        if a.check or not a.output or a.output.exists() or a.output.resolve()==(a.witness or a.migrate).resolve():
            ap.error("請提供尚不存在的 --output JSON 路徑；不覆寫輸入或已存在檔案")
        source=read_mapping(a.witness or a.migrate)
        result=witness_mapping(source,ref) if a.witness else migrate_catalog(source,ref)
        print("已核對下列素材（原 ID、類別、路徑、檔案 SHA256 均相同／建立見證）：")
        for aid,w in sorted(result["assetWitnesses"].items()):
            print(aid,w["kind"],w["path"],w["sha256"])
        # This is a review candidate, never installs into game automatically.
        with a.output.open("x",encoding="utf8",newline="\n") as f:
            f.write(canonical(result)+"\n")
        print("已產生待審 JSON；請親自核對，再執行 --apply-bindings。")
        return
    if a.output:
        ap.error("--output requires --witness or --migrate")
    if a.mapping:
        validate(read_mapping(a.mapping),ref)
        print("綁定檔驗證成功（不寫入遊戲）")
        return
    out=render_ref(ref)
    if a.check:
        assert TARGET.read_bytes()==out.encode("utf-8"), "Cue reference differs"
    else:
        TARGET.write_bytes(out.encode("utf-8"))
    print(len(ref["rows"]),"原稿 cue；",len(ref["assets"]),"可綁核准素材")


if __name__=="__main__": main()
