"""Synthetic media only. Real registry promotion is never exercised by this regression."""
import json
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import zlib

import asset_adoption as a
from build_catalog import ATLAS, render, verify_catalog


def png(w=2,h=2):
    def chunk(kind,data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data))
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress((b"\0"+b"\x30\x40\x50\xff"*w)*h))+chunk(b"IEND",b"")


def ogg():
    # Structurally valid for the project's metadata checker only; not playable audio.
    def page(flag, payload):
        header = b"OggS\x00"+bytes([flag])+b"\0"*20+b"\x01"
        return header+bytes([len(payload)])+payload
    packet=b"\x01vorbis"+b"\0"*4+struct.pack("<BI",1,48000)+b"\0"*13+b"\x01"
    return page(2,packet)+page(4,b"x")


def row(key,cat,state,use,path,spec="2x2"):
    return dict(zip(a.FIELDS,[key,cat,state,use,path,spec,"fixture","test"]))


class AdoptionTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix="iwt-adoption-")
        self.root=Path(self.tmp.name)/"source"
        self.root.mkdir()
        self.rows=[]
        for key in sorted(ATLAS):
            media="game/art/"+key+".png"
            self.put(media,png())
            self.rows.append(row(key,"背景" if key=="bg_classroom" else "立繪","已完成","引擎",media))
        self.add("bg_arch","背景","已完成","待接入","game/art/backdrops/arch.png")
        self.add("bg_corridor","背景","需修正","待接入","game/art/backdrops/corridor.png")
        self.add("intake_revision","待分類圖像","待審","參考","art/intake/revised.png")
        self.add("intake_cg","待分類圖像","待審","參考","art/intake/cg.png")
        self.add("intake_audio","聲音候選","待審","參考","art/intake/audio.ogg",ogg(),"48kHz / Vorbis OGG 單聲道")
        self.add("sfx_page","音效","尚未製作","待接入","","","48kHz / Vorbis OGG 單聲道")
        self.add("sheet_w17_old","道具","待審","待接入","art/a02/props/old.png",png(1114,300),"1114x300 RGBA PNG")
        self.add("sheet_w17_new","道具","待審","待接入","art/a02/props/new.png",png(1114,300),"1114x300 RGBA PNG")
        self.refresh()
        self.put("editor/approved-profiles.js",b"profile immutable")
        self.initial={p.relative_to(self.root).as_posix():p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

    def tearDown(self):
        self.tmp.cleanup()

    def put(self,rel,data):
        p=self.root/rel
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(data)
        return p

    def add(self,key,cat,review,use,path,data=None,spec="2x2"):
        if path:
            self.put(path,png() if data is None else data)
        self.rows.append(row(key,cat,review,use,path,spec))

    def refresh(self):
        self.put(a.REGISTRY,a.serialize(self.rows))
        self.put(a.CATALOG,render(self.root).encode())

    def unchanged(self):
        self.assertEqual(self.initial,{p.relative_to(self.root).as_posix():p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        self.assertFalse((self.root/a.JOURNAL).exists())

    def test_explicit_and_reuse_canonical(self):
        plan=a.make_plan(self.root,[("bg_arch","bg_arch"),("intake_revision","bg_corridor","background"),("intake_cg","cg_attic","cg"),("intake_audio","sfx_page","sfx")])
        self.unchanged()
        with self.assertRaisesRegex(ValueError,"確認"):
            a.apply(self.root,plan,"NO",True)
        with self.assertRaisesRegex(ValueError,"權利"):
            a.apply(self.root,plan,a.token(plan),False)
        self.unchanged()
        result=a.apply(self.root,plan,a.token(plan),True)
        self.assertFalse(result["formal_release_approved"])
        verify_catalog(self.root)
        rows={r["id"]:r for r in a.registry(self.root)}
        for entry in plan["entries"]:
            self.assertEqual((self.root/entry["source_path"]).read_bytes(),(self.root/entry["target_path"]).read_bytes())
            self.assertEqual(rows[entry["target_id"]]["使用"],"引擎")
        self.assertIn("source_bg_arch",rows)
        self.assertIn("source_bg_corridor",rows)
        self.assertEqual(rows["source_bg_arch"]["路徑"],"game/art/backdrops/arch.png")
        self.assertEqual(rows["source_bg_corridor"]["審核"],"需修正")
        self.assertEqual(rows["intake_revision"]["使用"],"參考")
        self.assertEqual(rows["cg_attic"]["類別"],"事件CG")
        self.assertEqual((self.root/"editor/approved-profiles.js").read_bytes(), self.initial["editor/approved-profiles.js"])
        with self.assertRaises(ValueError):
            a.apply(self.root,plan,a.token(plan),True)

    def test_guards(self):
        for selections in [
            [("bg_corridor","bg_corridor")],
            [("bg_arch","bg_classroom")],
            [("intake_cg","cg_test")],
            [("intake_audio","cg_test","cg")],
            [("intake_audio","anything","sfx")],
            [("intake_revision","spr_new_01","background")],
            [("sheet_w17_old","sheet_w17_old")],
            [("bg_arch","../../evil")],
        ]:
            with self.subTest(selections=selections), self.assertRaises(ValueError):
                a.make_plan(self.root,selections)
        self.unchanged()

    def test_pair(self):
        plan=a.make_plan(self.root,[("sheet_w17_old","sheet_w17_old"),("sheet_w17_new","sheet_w17_new")])
        a.apply(self.root,plan,a.token(plan),True)
        verify_catalog(self.root)
        for key in a.PAIR:
            self.assertTrue((self.root/f"game/art/sheets/{key}.png").exists())

    def test_stale_source_and_tampered_plan(self):
        plan=a.make_plan(self.root,[("bg_arch","bg_arch")])
        forged=json.loads(json.dumps(plan))
        forged["entries"][0]["target_path"]="game/art/evil.png"
        with self.assertRaisesRegex(ValueError,"變更"):
            a.apply(self.root,forged,a.token(forged),True)
        self.unchanged()
        p=self.root/"game/art/backdrops/arch.png"
        p.write_bytes(png(3,2))
        with self.assertRaises(ValueError):
            a.apply(self.root,plan,a.token(plan),True)
        p.write_bytes(self.initial["game/art/backdrops/arch.png"])
        self.unchanged()

    def test_rollback_if_compile_fails(self):
        plan=a.make_plan(self.root,[("bg_arch","bg_arch")])
        with patch("asset_adoption.render",side_effect=ValueError("synthetic compile failure")):
            with self.assertRaisesRegex(ValueError,"synthetic"):
                a.apply(self.root,plan,a.token(plan),True)
        self.unchanged()

    def test_existing_author_bindings_preserved(self):
        from part1_bindings import reference,empty,witness_mapping,validate,read_mapping
        from build_part1_bindings import render_ref
        src={"chapters":[{"id":"chapter1","blocks":[{"kind":"direction","text":"scene bg_classroom"}]}]}
        self.put(a.PART1_SOURCE,json.dumps(src).encode())
        ref=reference(src,root=self.root,verify_files=True)
        self.put(a.CUE_REF,render_ref(ref).encode())
        m=empty(ref);m["bindings"]={ref["rows"][0]["id"]:"bg_classroom"}
        prior=json.dumps(m).encode()
        self.put(a.BINDINGS,prior)
        plan=a.make_plan(self.root,[("bg_arch","bg_arch")])
        self.assertEqual(plan["binding_witness"]["version"],2)
        result=a.apply(self.root,plan,a.token(plan),True)
        self.assertEqual((self.root/a.BINDINGS).read_bytes(),prior)
        new_ref=reference(src,root=self.root,verify_files=True)
        self.assertEqual((self.root/a.CUE_REF).read_bytes(),render_ref(new_ref).encode())
        migrated=result["mapping_review_candidate"]
        self.assertEqual(migrated["bindings"],m["bindings"])
        validate(migrated,new_ref,root=self.root)
        self.assertNotEqual(migrated["catalogRevision"],m["catalogRevision"])

    def test_actual_cli(self):
        plan=self.root.parent/"plan.json"
        base=[sys.executable,"-X","utf8",str(Path(a.__file__)),"--source",str(self.root)]
        result=subprocess.run(base+["plan",str(plan),"intake_cg=cg_attic:cg"],text=True,capture_output=True,encoding="utf8")
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        code=json.loads(result.stdout)["confirmation_code"]
        result=subprocess.run(base+["apply",str(plan),"--confirm",code,"--rights-confirmed"],text=True,capture_output=True,encoding="utf8")
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertTrue(json.loads(result.stdout)["catalog_verified"])


if __name__=="__main__":
    unittest.main(verbosity=2)
