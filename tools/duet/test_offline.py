"""Test isolation and routing without SDK, network or changing the repository."""
import subprocess
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from offline import ROOT, output_path, run

class OfflineTests(unittest.TestCase):
    def test_paths(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for path in (ROOT, ROOT / "new", ROOT.parent, root, root / "missing" / "child"):
                with self.subTest(path=path), self.assertRaises(ValueError):
                    output_path(path)
            self.assertEqual(output_path(root / "next"), root / "next")

    def test_check_without_build(self):
        with patch("offline.subprocess.run") as cmd, patch("offline.build") as stage:
            run("check")
            stage.assert_not_called()
            self.assertEqual(cmd.call_count, 1)
            self.assertTrue(str(cmd.call_args.args[0][-1]).endswith("check.py"))

    def test_stage_uses_only_new_workspace(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "stage"
            with patch("offline.subprocess.run") as cmd, patch("offline.build") as stage:
                run("stage", out)
                stage.assert_called_once_with(ROOT / "game/duet", out / "IWT")
                self.assertTrue((out / "preview-saves").is_dir())
                self.assertEqual(cmd.call_args.kwargs["env"]["RENPY_PATH_TO_SAVES"],
                                 str(out / "preview-saves"))
                with self.assertRaises(ValueError):
                    run("stage", out)
                self.assertEqual(stage.call_count, 1)

    def test_play_after_successful_lint_only(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "preview"
            with patch("offline.discover_sdk", return_value=Path(folder)), patch("offline.subprocess.run") as cmd, patch("offline.build"):
                cmd.side_effect = [None, subprocess.CalledProcessError(1, "lint")]
                with self.assertRaises(subprocess.CalledProcessError):
                    run("play", out)
                self.assertEqual(cmd.call_count, 2)
                self.assertIn("lint", cmd.call_args.args[0])
                self.assertTrue((out / "offline.log").is_file())

    def test_build_requires_baseline_before_output(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "dist"
            with patch("offline.discover_sdk", return_value=Path(folder)):
                with self.assertRaisesRegex(ValueError, "baseline"):
                    run("build", out)
            self.assertFalse(out.exists())

if __name__ == "__main__":
    unittest.main()
