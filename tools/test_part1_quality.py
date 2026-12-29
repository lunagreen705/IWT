"""Test isolated snapshots and the real command-line entry point, including failed checks."""
from pathlib import Path
from tempfile import TemporaryDirectory
import contextlib
import csv
import io
import json
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

from part1_quality import collect, main, render, run_tests

HERE = Path(__file__).resolve().parent


def write_rows(path, fields, rows, delimiter=","):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, delimiter=delimiter)
        writer.writerow(fields)
        writer.writerows(rows)


def fixture(root):
    for path in ("writing","docs","game/art","tools"):
        (root / path).mkdir(parents=True)
    chapter = {"id":"chapter_one", "title":"<script>alert(1)</script> 章一", "blocks":[
        {"kind":"narration", "text":"作者原文"},
        {"kind":"direction", "text":"scene bg_room with dissolve"},
        {"kind":"menu", "text":"menu:  # 玩家互動選項分支\n▸ 選項 A｜留下 $ flag_stay = True\nplay sound cue\n▸ 選項 B｜離開 $ flag_leave = True\n離開"},
    ]}
    (root / "writing/part1-source.json").write_text(json.dumps({"schema":1,"revision":"r1","chapters":[chapter]},ensure_ascii=False),encoding="utf8")
    write_rows(root / "docs/part1-cues.tsv", ("chapter","block","branch","author_cue","status"), [
        ("chapter_one","2","","scene bg_room with dissolve","已接入背景；轉場待審"),
        ("chapter_one","3","A","play sound cue","靜音；待核准"),], "\t")
    write_rows(root / "docs/assets.csv", ("id","類別","審核","使用","路徑","場景或事件"), [
        ("bg_room","背景","已完成","引擎","game/art/one.png","章一"),
        ("bg_candidate","背景","待審","待接入","game/art/two.png","章一"),
        ("sfx_unmade","音效","尚未製作","待接入","","章一"),
    ])
    (root / "game/art/one.png").write_bytes(b"test-only")
    (root / "game/art/two.png").write_bytes(b"test-only")
    (root / "game/part1_reading.rpy").write_text("script")
    (root / "game/part1_ui.rpy").write_text("script")
    (root / "tools/build_part1.py").write_text("import sys; assert '--check' in sys.argv; print('OK generated')")
    (root / "tools/test_part1.py").write_text("print('OK static')")
    (root / "tools/check_assets.py").write_text("print('SKIP media fixture')")
    (root / "tools/verify.py").write_text("raise SystemExit(7)")
    shutil.copyfile(HERE / "part1_quality.py",root / "tools/part1_quality.py")


class QualityTests(unittest.TestCase):
    def test_snapshot_and_escaping(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp); fixture(root)
            report=collect(root)
            self.assertEqual(report["issues"], [])
            self.assertEqual(report["source"]["menus"],1)
            self.assertEqual(report["source"]["flags"],2)
            self.assertEqual(report["cue_buckets"],{"partial":1,"pending":1})
            self.assertEqual(report["assets"]["engine_present_complete"],1)
            self.assertEqual(len(report["approval_rows"]),2)
            report["generated_at"]="test"
            page=render(report)
            self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", page)
            self.assertNotIn("<script>alert(1)</script>",page)
            self.assertIn("總監／A 組待處理",page)
            self.assertIn("未發現本報告能辨識的結構／路徑問題",page)

    def test_installed_binding_counts_vs_generated_cues(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp); fixture(root)
            mapping=root/"writing/part1-bindings.json"
            m={"format":"iwt-part1-cue-bindings","version":1,"sourceRevision":"a"*64,"catalogRevision":"b"*64,
               "bindings":{"cue_"+"c"*32:"bg_room"}}
            mapping.write_text(json.dumps(m),encoding="utf8")
            stale=collect(root)
            self.assertIn("cue_mapping_mismatch",{x["code"] for x in stale["issues"]})
            cues=root/"docs/part1-cues.tsv"
            cues.write_text(cues.read_text(encoding="utf8").replace("已接入背景；轉場待審",
                "已接入核准素材｜bg_room；原轉場／同步效果待審"),encoding="utf8")
            matched=collect(root)
            self.assertEqual(matched["issues"],[])
            self.assertEqual({k:matched["bindings"][k] for k in ("installed","mapped_cues","selected","version","witnesses")},
                             {"installed":True,"mapped_cues":1,"selected":1,"version":1,"witnesses":0})
            self.assertEqual(matched["chapters"][0]["mapped"],1)
            self.assertIn("writing/part1-bindings.json",matched["inputs"])
            self.assertNotEqual(stale["input_digest"],matched["input_digest"])
            mapping.unlink()
            self.assertIn("cue_mapping_missing",{x["code"] for x in collect(root)["issues"]})

    def test_v2_witness_shape_and_rejected_unsafe_or_extra_witness(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp); fixture(root)
            mapping=root/"writing/part1-bindings.json"
            m={"format":"iwt-part1-cue-bindings","version":2,"sourceRevision":"a"*64,"catalogRevision":"b"*64,
               "bindings":{"cue_"+"c"*32:"bg_room"},
               "assetWitnesses":{"bg_room":{"kind":"background","path":"art/one.png","sha256":"a"*64}}}
            mapping.write_text(json.dumps(m),encoding="utf8")
            cues=root/"docs/part1-cues.tsv"
            cues.write_text(cues.read_text(encoding="utf8").replace("已接入背景；轉場待審",
                "已接入核准素材｜bg_room；原轉場／同步效果待審"),encoding="utf8")
            matched=collect(root)
            self.assertEqual(matched["issues"],[])
            self.assertEqual(matched["bindings"]["version"],2)
            self.assertEqual(matched["bindings"]["witnesses"],1)
            for mutate in (
                lambda body:body["assetWitnesses"].clear(),
                lambda body:body["assetWitnesses"]["bg_room"].update(path="art/../../private"),
                lambda body:body["assetWitnesses"]["bg_room"].update(sha256="bad"),
                lambda body:body["assetWitnesses"].update(bg_candidate=body["assetWitnesses"]["bg_room"]),
                lambda body:body.update(version=True),
                lambda body:body.update(version=1), # witness forbidden in v1
            ):
                from copy import deepcopy
                bad=deepcopy(m);mutate(bad);mapping.write_text(json.dumps(bad),encoding="utf8")
                check=collect(root)
                self.assertIn("cue_mapping_invalid",{x["code"] for x in check["issues"]})
            mapping.write_text('{"version":1,"version":2}',encoding="utf8")
            self.assertIn("cue_mapping_invalid",{x["code"] for x in collect(root)["issues"]})

    def test_real_v2_compiled_pipeline_if_available(self):
        # In a full checkout, exercise the real sibling compiler and witness
        # validator on an isolated copy of current source/catalog. Synthetic
        # fixture image bytes never enter the real game.
        project=HERE.parent
        needed=("tools/part1_bindings.py","tools/build_part1.py","tools/dos_010.py","writing/dos-010-opening.json","tools/part1_vfx_cues.py","writing/part1-vfx-cues.json","tools/part1_vfx_completion.py","writing/part1-vfx-completion.json","tools/build_part1_bindings.py","tools/part1_performance.py",
                "tools/test_part1.py","writing/part1-source.json","docs/assets.csv","game/catalog.rpy",
                "game/part1_ui.rpy","game/menu.rpy")
        if not all((project/x).is_file() for x in needed):
            self.skipTest("requires complete first-part tools and source")
        import base64
        from part1_bindings import reference, empty, witness_mapping
        original=json.loads((project/"writing/part1-source.json").read_text(encoding="utf8"))
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            for relative in needed+("tools/part1_quality.py",):
                dest=root/relative;dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(project/relative,dest)
            ref=reference(original, root=root)
            asset=next(a for a in ref["assets"] if a["kind"]=="background" and a["path"].endswith(".png"))
            cue=next(c for c in ref["rows"] if c["kind"]=="background")
            png=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgaPj/HwAEggJ/59habAAAAABJRU5ErkJggg==")
            chosen=root/"game"/asset["path"];chosen.parent.mkdir(parents=True,exist_ok=True);chosen.write_bytes(png)
            m=empty(ref);m["bindings"][cue["id"]]=asset["id"]
            exported=root/"export.json"
            def install(mapping):
                exported.write_text(json.dumps(mapping),encoding="utf8")
                subprocess.run([sys.executable,str(root/"tools/build_part1.py"),"--apply-bindings",str(exported)],
                               cwd=root,check=True,capture_output=True,timeout=30)
            def report():
                # The isolated checkout intentionally lacks other media. We
                # compare only cue-map classifications, not repository health.
                subprocess.run([sys.executable,str(root/"tools/part1_quality.py")],cwd=root,
                               capture_output=True,timeout=30)
                return json.loads((root/"local/part1-quality.json").read_text(encoding="utf8"))
            install(m)
            checked=report()
            self.assertEqual(checked["bindings"]["version"],1)
            self.assertIn("v1 無原始 SHA-256",checked["bindings"]["validation"])
            witnessed=witness_mapping(m,ref,root=root)
            install(witnessed)
            current=report()
            self.assertEqual(current["bindings"]["witnesses"],1)
            self.assertEqual(current["bindings"]["mapped_cues"],1)
            self.assertIn("SHA-256 見證通過",current["bindings"]["validation"])
            chosen.write_bytes(png+b"tamper")
            tampered=report()
            self.assertIn("cue_mapping_asset_changed",{x["code"] for x in tampered["issues"]})
            chosen.write_bytes(png)
            catalog=root/"game/catalog.rpy"
            old_catalog=catalog.read_text(encoding="utf8")
            self.assertNotIn("iwt_quality_fixture_bg",old_catalog)
            catalog.write_text(old_catalog.replace("iwt_catalog = {","iwt_catalog = {\n        'iwt_quality_fixture_bg': 'art/iwt_quality_fixture.png',",1),encoding="utf8")
            with (root/"docs/assets.csv").open("a",encoding="utf8",newline="") as f:
                csv.writer(f).writerow(["iwt_quality_fixture_bg","背景","已完成","引擎","game/art/iwt_quality_fixture.png","1x1","測試","測試"])
            (root/"game/art/iwt_quality_fixture.png").write_bytes(png)
            stale=report()
            self.assertIn("cue_mapping_catalog_stale",{x["code"] for x in stale["issues"]})
            self.assertIn("遷移候選條件",stale["bindings"]["validation"])
            self.assertEqual(json.loads((root/"writing/part1-bindings.json").read_text(encoding="utf8")),witnessed)
            chosen.write_bytes(png+b"tamper")
            stale_tampered=report()
            self.assertIn("既選素材或見證不相符",stale_tampered["bindings"]["validation"])
            self.assertTrue(any("SHA256 改變" in x["detail"] for x in stale_tampered["issues"]))
            self.assertIn("cue_mapping_asset_changed",{x["code"] for x in stale_tampered["issues"]})
            changed=json.loads((root/"writing/part1-source.json").read_text(encoding="utf8"))
            direction=next(b for b in changed["chapters"][0]["blocks"] if b["kind"]=="direction")
            direction["text"]+="\n# fixture changed cue"
            (root/"writing/part1-source.json").write_text(json.dumps(changed),encoding="utf8")
            stale_source=report()
            self.assertIn("cue_mapping_source_stale",{x["code"] for x in stale_source["issues"]})

    def test_faults_and_stale_cues(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp); fixture(root)
            with (root / "docs/assets.csv").open("a",encoding="utf8") as f:
                f.write("bad,背景,待審,引擎,../danger.png,章一\n")
            (root / "game/art/one.png").unlink()
            with (root / "docs/part1-cues.tsv").open("a",encoding="utf8") as f:
                f.write("chapter_one\t999\tA\tplay sound cue\t靜音\n")
                f.write("chapter_one\t3\tB\tplay sound cue\t靜音\n")
            report=collect(root)
            codes={x["code"] for x in report["issues"]}
            self.assertTrue({"asset_path","asset_file_missing","asset_unapproved_engine","cue_reference"}.issubset(codes))
            self.assertEqual(report["assets"]["engine_present_complete"],0)
            self.assertEqual(sum(x["code"]=="cue_reference" for x in report["issues"]),2)

    def test_quick_and_full_cli_and_no_author_write(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp); fixture(root)
            before={x.relative_to(root):x.read_bytes() for x in root.rglob("*") if x.is_file()}
            entry=root / "tools/part1_quality.py"
            for option, expected in [(None,0),("--run",0),("--full",1)]:
                proc=subprocess.run([sys.executable,str(entry)]+([option] if option else []),
                                    cwd=root.parent,capture_output=True,encoding="utf8",timeout=30)
                self.assertEqual(proc.returncode,expected,proc.stderr)
                self.assertTrue((root/"local/part1-quality.html").is_file())
                report=json.loads((root/"local/part1-quality.json").read_text(encoding="utf8"))
                states=[t["state"] for t in report["tests"]]
                want=["not_run"]*4 if option is None else ["passed","passed","not_run","not_run"] if option=="--run" else ["passed","passed","passed_with_skips","failed"]
                self.assertEqual(states,want)
            for path, data in before.items():
                self.assertEqual((root/path).read_bytes(),data)
            self.assertEqual({p.name for p in (root/"local").iterdir()},{"part1-quality.html","part1-quality.json"})
            with patch("part1_quality.webbrowser.open",return_value=True) as browser, contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--run","--open"],root),0)
                browser.assert_called_once_with((root/"local/part1-quality.html").resolve().as_uri())

    def test_missing_tool_distinct_from_failed(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp); fixture(root)
            (root/"tools/build_part1.py").unlink()
            results=run_tests(root, "quick")
            self.assertEqual(results[0]["state"], "blocked")
            self.assertEqual(results[1]["state"], "passed")

    def test_malformed_input_still_produces_report(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp); fixture(root)
            (root/"writing/part1-source.json").write_text("{bad",encoding="utf8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main([],root),1)
            report=json.loads((root/"local/part1-quality.json").read_text(encoding="utf8"))
            self.assertIn("source_invalid",{x["code"] for x in report["issues"]})
            self.assertEqual(report["assets"]["total"],3)

    def test_symlink_output_rejected(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp); fixture(root)
            safe=root/"do-not-overwrite.txt";safe.write_text("unchanged")
            (root/"local").mkdir()
            try:
                (root/"local/part1-quality.json").symlink_to(safe)
            except (NotImplementedError,OSError):
                self.skipTest("symlink cannot be created")
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    main([],root)
            self.assertEqual(safe.read_text(),"unchanged")

if __name__ == "__main__":
    unittest.main(verbosity=2)
