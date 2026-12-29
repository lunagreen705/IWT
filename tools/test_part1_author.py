"""Stdlib regression for repository author desk and isolated revision generation."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import tempfile
import unittest

import part1_author as author
from build_part1 import menu_parts


class AuthorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = author.SOURCE.read_bytes()
        cls.base = author.loads(cls.source.decode("utf-8"))

    def tearDown(self):
        self.assertEqual(author.SOURCE.read_bytes(), self.source)

    def changed(self):
        thesis = deepcopy(self.base)
        chapter = thesis["chapters"][1]
        body = next(b for b in chapter["blocks"] if b["kind"] == "narration")
        body["text"] += "【修訂測試】[a]{b}"
        chapter["blocks"].insert(1, {"kind": "narration", "text": "新增正文。"})
        menu = next(b for b in chapter["blocks"] if b["kind"] == "menu")
        parts = menu_parts(menu["text"])
        menu["text"] = menu["text"].replace(parts[0][1], parts[0][1] + "修訂選項。", 1)
        return thesis

    def test_generated_offline_file_is_current(self):
        self.assertEqual(author.HTML.read_bytes(), author.build_html())
        self.assertEqual(author.read_revision(author.HTML), self.base)
        self.assertNotIn(b'<script src=', author.HTML.read_bytes())

    def test_dos010_is_visible_and_archived_prologue_cannot_be_silently_edited(self):
        opening = author.active_opening()
        if opening is None:
            self.skipTest("fixture has no director-approved DOS overlay")
        self.assertEqual(len(opening["pages"]), 72)
        self.assertIn('游標在螢幕上跳舞著。'.encode(), author.build_html())
        self.assertEqual(author.read_revision(author.HTML), self.base)
        revision = deepcopy(self.base)
        next(b for b in revision["chapters"][0]["blocks"] if b["kind"]=="narration")["text"] += "（不可靜默套用的舊稿修訂）"
        with self.assertRaisesRegex(ValueError, "DOS 0.10"):
            author.validate_revision(self.base, revision)

    def test_edited_prose_and_menu_roundtrip(self):
        data = self.changed()
        script, cues = author.validate_revision(self.base, data)
        self.assertIn("【修訂測試】[[a]{{b}", script)
        self.assertIn("新增正文。", script)
        self.assertIn("修訂選項。", script)
        original = author.cue_inventory(self.base)
        import csv, io
        def identity(text):
            return [(r["chapter"],r["branch"],r["author_cue"]) for r in csv.DictReader(io.StringIO(text), delimiter="\t")]
        self.assertEqual(identity(cues), identity(original))
        with tempfile.TemporaryDirectory(prefix="iwt-revision-") as temp:
            temp = Path(temp)
            inp = temp / "稿件.html"
            inp.write_bytes(author.build_html(data))
            self.assertEqual(author.read_revision(inp), data)
            output = temp / "修訂測試"
            report = author.prepare_revision(inp, output)
            self.assertEqual(report["changed_chapters"], 1)
            self.assertFalse(report["formal_release_approved"])
            self.assertEqual(author.loads((output/"writing/part1-source.json").read_text(encoding="utf8")),data)
            for path, expected in report["files"].items():
                self.assertEqual(sha256((output/path).read_bytes()).hexdigest(),expected)
            with self.assertRaises(ValueError):
                author.prepare_revision(inp, output)
            other = temp / "another"
            self.assertEqual(report,author.prepare_revision(inp,other))
            for path in report["files"]:
                self.assertEqual((output/path).read_bytes(),(other/path).read_bytes())

    def test_invalid_and_malicious_revision_rejected(self):
        def bad(mutator):
            data = deepcopy(self.base)
            mutator(data)
            with self.assertRaises((ValueError, AssertionError, TypeError)):
                author.validate_revision(self.base,data)
        bad(lambda d: d["chapters"].reverse())
        bad(lambda d: d["source"].update(name="tampered.docx"))
        bad(lambda d: d["chapters"][0].update(view="Other POV"))
        bad(lambda d: d["chapters"][0]["blocks"].pop(0))
        bad(lambda d: d["chapters"][0]["blocks"].insert(0, {"kind":"narration","text":"play sound \"hidden.ogg\""}))
        bad(lambda d: d["chapters"][0]["blocks"].insert(0, {"kind":"dialogue","text":"未知演員 「冒名台詞」"}))
        def mutate_menu(d):
            b=next(b for c in d["chapters"] for b in c["blocks"] if b["kind"]=="menu")
            b["text"]=b["text"].replace("flag_ch01_tea_bold", "flag_injected")
        bad(mutate_menu)
        def mutate_branch_cue(d):
            b=next(b for c in d["chapters"] for b in c["blocks"] if b["kind"]=="menu" and "play sound" in b["text"])
            b["text"]=b["text"].replace("blueprint_align_chime","evil")
        bad(mutate_branch_cue)

    def test_author_revision_retains_installed_approved_binding(self):
        from base64 import b64decode
        from unittest.mock import patch
        from part1_bindings import reference, empty
        import csv
        with tempfile.TemporaryDirectory(prefix="iwt-author-bind-") as t:
            parent=Path(t); root=parent/"repo"
            (root/"game/art").mkdir(parents=True)
            (root/"docs").mkdir()
            (root/"writing").mkdir()
            original=root/"writing/part1-source.json";original.write_bytes(self.source)
            (root/"game/catalog.rpy").write_text("init -3 python:\n    iwt_catalog = {'bg_test':'art/test.png'}\n",encoding="utf8")
            with (root/"docs/assets.csv").open("w",encoding="utf8",newline="") as f:
                w=csv.writer(f);w.writerow(["id","類別","審核","使用","路徑","規格","場景或事件","備註"])
                w.writerow(["bg_test","背景","已完成","引擎","game/art/test.png","fixture","fixture",""])
            (root/"game/art/test.png").write_bytes(b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgaPj/HwAEggJ/59habAAAAABJRU5ErkJggg=="))
            ref=reference(self.base,root=root)
            mapping=empty(ref)
            key=next(r["id"] for r in ref["rows"] if r["kind"]=="background")
            mapping["bindings"][key]="bg_test"
            mapping_file=root/"writing/part1-bindings.json"
            mapping_file.write_bytes(author.json_bytes(mapping))
            valid=parent/"edited.json";valid.write_bytes(author.json_bytes(self.changed()))
            with patch.object(author,"ROOT",root),patch.object(author,"SOURCE",original):
                approved=parent/"approved-output"
                report=author.prepare_revision(valid,approved)
                self.assertTrue(report["bindings"]["installed"])
                self.assertEqual(report["bindings"]["sha256"],sha256(mapping_file.read_bytes()).hexdigest())
                self.assertIn('$ iwt_part1_bg = "bg_test"',(approved/"game/part1_reading.rpy").read_text(encoding="utf8"))
                self.assertIn("bg_test",(approved/"docs/part1-cues.tsv").read_text(encoding="utf8"))
                mapping["sourceRevision"]="stale";mapping_file.write_bytes(author.json_bytes(mapping))
                denied=parent/"denied"
                with self.assertRaises(ValueError):
                    author.prepare_revision(valid,denied)
                self.assertFalse(denied.exists())
                self.assertEqual(original.read_bytes(),self.source)

    def test_inert_import_and_no_overwrite(self):
        with tempfile.TemporaryDirectory(prefix="iwt-revision-") as temp:
            temp = Path(temp)
            inp = temp/"fake.html"
            inp.write_text('<script id="manuscript" type="application/json">'+json.dumps(self.base,ensure_ascii=False)+'</script><script>throw Error("must not execute");</script>',encoding="utf8")
            self.assertEqual(author.read_revision(inp),self.base)
            inp.write_text(inp.read_text(encoding="utf8")+'<script id="manuscript" type="application/json">{}</script>',encoding="utf8")
            with self.assertRaises(ValueError):
                author.read_revision(inp)
            malicious = temp/"tampered.json"
            malicious.write_text('{"schema":1,"schema":1}',encoding="utf8")
            with self.assertRaises(ValueError):
                author.read_revision(malicious)
            valid = temp/"valid.json";valid.write_bytes(author.json_bytes(self.base))
            with self.assertRaises(ValueError):
                author.prepare_revision(valid,author.ROOT/"new-revision")
            self.assertFalse((author.ROOT/"new-revision").exists())

if __name__=="__main__":
    unittest.main()
