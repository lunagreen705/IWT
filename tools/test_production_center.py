"""Entry point and fixed-command routing: no AI, network or external deps."""
import subprocess
import os
import tempfile
from pathlib import Path
import unittest
from html.parser import HTMLParser
from unittest.mock import patch
from production_center import PAGES, PROGRAMS, LABELS, ROOT, launch, path_for, apply_cues

class ProductionCenterTests(unittest.TestCase):
    def test_all_real_entry_points(self):
        self.assertEqual(set(PAGES) | set(PROGRAMS), {"home"} | {row[0] for row in LABELS})
        for key in (*PAGES, *PROGRAMS):
            self.assertTrue(path_for(key).is_file(), key)
        if os.name == "nt":
            argv = ["cmd.exe", "/d", "/c", str(ROOT/"IWT-Start.cmd"), "--check"]
        else:
            argv = ["sh", str(ROOT/"IWT-Start.sh"), "--check"]
        result = subprocess.run(argv, cwd=ROOT.parent, capture_output=True, text=True, encoding="utf-8", timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("OK "), len(PAGES)+len(PROGRAMS))

    def test_browser_landing_links(self):
        page = path_for("home")
        class Links(HTMLParser):
            def __init__(self):
                super().__init__()
                self.links = []
            def handle_starttag(self, tag, attrs):
                if tag == "a":
                    self.links.extend(value for key, value in attrs if key == "href")
        parser = Links()
        parser.feed(page.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(parser.links), 8)
        for href in parser.links:
            self.assertNotIn("://", href)
            path = (page.parent / href).resolve()
            self.assertTrue(path.is_relative_to(ROOT.resolve()))
            self.assertTrue(path.is_file(), href)

    def test_explicit_cue_application_stops_on_validation_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            mapping = root / "user choice.json"
            mapping.write_text("{}", encoding="utf-8")
            with patch("production_center.subprocess.run") as run:
                run.return_value = subprocess.CompletedProcess([], 1, "invalid map")
                with self.assertRaisesRegex(ValueError, "invalid map"):
                    apply_cues(mapping, root)
                self.assertEqual(run.call_count, 1)
            with patch("production_center.subprocess.run") as run:
                run.return_value = subprocess.CompletedProcess([], 0, "OK")
                self.assertEqual(run.call_count, 0)
                self.assertEqual(apply_cues(mapping, root).count("OK"), 3)
                self.assertEqual(run.call_count, 3)
                script_names = [Path(c.args[0][1]).name for c in run.call_args_list]
                self.assertEqual(script_names, ["build_part1_bindings.py", "build_part1.py", "build_part1.py"])

    def test_duo30_cannot_apply_legacy_cues(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            game = root / "game"
            game.mkdir()
            target = game / "part1_reading.rpy"
            target.write_text("label duo_chapter_00:\n    return\n", encoding="utf-8")
            before = target.read_bytes()
            mapping = root / "user choice.json"
            mapping.write_text("{}", encoding="utf-8")
            with patch("production_center.subprocess.run") as run:
                with self.assertRaisesRegex(ValueError, "DUO30"):
                    apply_cues(mapping, root)
                run.assert_not_called()
            self.assertEqual(before, target.read_bytes())

    def test_routing_is_fixed_and_offline(self):
        with tempfile.TemporaryDirectory(prefix="IWT test root ") as folder:
            root = Path(folder)
            for action in (*PAGES, *PROGRAMS):
                rel = PAGES[action] if action in PAGES else PROGRAMS[action][0]
                path = root/rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
                with patch("production_center.webbrowser.open", return_value=True) as browser, patch("production_center.subprocess.Popen") as process:
                    launch(action, root)
                    if action in PAGES:
                        browser.assert_called_once_with(path.resolve().as_uri())
                        process.assert_not_called()
                    else:
                        argv = process.call_args.args[0]
                        self.assertEqual(argv[1:], [str(path), *PROGRAMS[action][1:]])
                        self.assertEqual(process.call_args.kwargs, {"cwd": root})
                        browser.assert_not_called()
            with self.assertRaises(ValueError):
                launch("../../arbitrary", root)
            with self.assertRaises(ValueError):
                launch("author", root)
            (root/PAGES["duo_story"]).unlink()
            with self.assertRaises(FileNotFoundError):
                launch("duo_story", root)

if __name__ == "__main__":
    unittest.main()
