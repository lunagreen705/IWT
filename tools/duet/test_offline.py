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

    def test_resume_reuses_compiled_preview_and_private_saves(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "source"
            (source / "game").mkdir(parents=True)
            (source / "game/script.rpy").write_bytes(b"label start:\n    return\n")
            out = root / "preview"
            seen = []
            def stage(_media, project):
                (project / "game").mkdir(parents=True)
                (project / "game/script.rpy").write_bytes((source / "game/script.rpy").read_bytes())
            def command(args, **kw):
                if "lint" in args:
                    (out / "IWT/game/script.rpyc").write_bytes(b"same compiled statement id")
                    (out / "IWT/game/cache").mkdir()
                    (out / "IWT/game/cache/bytecode-312.rpyb").write_bytes(b"engine cache")
                    (out / "IWT/game/saves").mkdir()
                    (out / "IWT/game/saves/persistent").write_bytes(b"engine generated state")
                elif args[-1] == str(out / "IWT"):
                    private = Path(kw["env"]["RENPY_PATH_TO_SAVES"])
                    self.assertEqual(private, out / "preview-saves")
                    slot = private / "synthetic.save"
                    if slot.exists():
                        self.assertEqual(slot.read_bytes(), b"unchanged slot")
                        seen.append("resume")
                    else:
                        slot.write_bytes(b"unchanged slot")
                        (out / "IWT/game/saves/1-1-LT1.save").write_bytes(b"local duplicate")
                        seen.append("new")
            with patch("offline.ROOT", source), patch("offline.MODULES", ["script"]), patch("offline.resources", return_value=set()), patch("offline.discover_sdk", return_value=root), patch("offline.build", side_effect=stage) as build, patch("offline.subprocess.run", side_effect=command) as cmd:
                run("play", out)
                original = (out / "IWT/game/script.rpyc").read_bytes()
                run("resume", out)
                self.assertEqual(seen, ["new", "resume"])
                self.assertEqual(build.call_count, 1)
                self.assertEqual(sum("lint" in c.args[0] for c in cmd.call_args_list), 1)
                self.assertEqual((out / "IWT/game/script.rpyc").read_bytes(), original)
                self.assertFalse((out / "preview.lock").exists())
                # Local save files are legitimate; additional script files are not.
                self.assertEqual((out / "IWT/game/saves/1-1-LT1.save").read_bytes(), b"local duplicate")
                extra = out / "IWT/game/saves/extra.rpy"
                extra.write_bytes(b"unapproved script")
                with self.assertRaisesRegex(ValueError, "額外：game/saves/extra.rpy"):
                    run("resume", out)
                extra.unlink()
                # A changed compiled script or source must not touch the save.
                (out / "IWT/game/script.rpyc").write_bytes(b"mismatch")
                before = cmd.call_count
                with self.assertRaisesRegex(ValueError, "已改變"):
                    run("resume", out)
                self.assertEqual(cmd.call_count, before)
                (out / "IWT/game/script.rpyc").write_bytes(original)
                (source / "game/script.rpy").write_bytes(b"label start:\n    pass\n")
                with self.assertRaisesRegex(ValueError, "來源不同"):
                    run("resume", out)
                self.assertEqual(cmd.call_count, before)
                self.assertEqual((out / "preview-saves/synthetic.save").read_bytes(), b"unchanged slot")

    def test_build_requires_baseline_before_output(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "dist"
            with patch("offline.discover_sdk", return_value=Path(folder)):
                with self.assertRaisesRegex(ValueError, "baseline"):
                    run("build", out)
            self.assertFalse(out.exists())

if __name__ == "__main__":
    unittest.main()
