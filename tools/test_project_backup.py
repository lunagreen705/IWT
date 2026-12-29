"""Offline regression: actual CLI, archive integrity, exclusions and safe recovery."""
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

from project_backup import MANIFEST, inventory, snapshot, restore, verify, alias_check, permitted

SCRIPT = Path(__file__).with_name("project_backup.py")
WRAPPER = SCRIPT.parents[1] / "IWT-Backup.sh"


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="iwt-backup-")
        self.root = Path(self.tmp.name)
        self.source = self.root / "工作 目錄"
        self.files = {
            "README.md": "IWT",
            "AGENTS.md": "規則",
            "HANDOFF.md": "交接",
            "game/script.rpy": 'label start:\n    "test"\n',
            "game/catalog.rpy": "catalog",
            "writing/part1-source.json": '{"script":"作者文本"}',
            "docs/assets.csv": "id,審核,使用,路徑\nready,已完成,引擎,game/art/ready.png\ncandidate,待審,待接入,art/a02/props/candidate.png\npreview,已完成,參考,game/art/backdrops/preview.png\n",
            "game/art/ready.png": b"approved",
            "game/art/backdrops/preview.png": b"candidate 1",
            "art/a02/props/candidate.png": b"candidate 2",
            "art/a02/source/draft.psd": b"reference original",
            "vendor/noto/font.part0": b"font half 0",
            "vendor/noto/font.part1": b"font half 1",
            "art/source-import.json": '{"reference":"metadata"}',
            "tools/project_backup.py": "backup tool",
            ".github/workflows/check.yml": "jobs: {}",
            "IWT-Backup.cmd": "@echo off",
            "writing/新草稿.docx": b"new author draft",
        }
        self.excluded = {
            ".git/config": "private token",
            "game/saves/hidden.json": "private player data",
            "game/cache/foo.json": "cache",
            "docs/.env": "secret",
            "writing/private_notes.json": "test name not a secret suffix but known directory policy",
            "docs/api-key.json": "secret",
            "tools/config_credentials.json": "secret",
            "art/a03/unrelated.zip": "zip",
            "other/private.txt": "unrelated",
            "local/manuscript.json": "not selected",
        }
        # Do not assume arbitrary innocent filenames are secrets; explicit private directory only.
        self.excluded.pop("writing/private_notes.json")
        for name, data in {**self.files, **self.excluded}.items():
            self.write(name, data)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, data):
        p = self.source / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data if isinstance(data, bytes) else data.encode())
        return p

    def cli(self, *args, expected=0):
        p = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return json.loads(p.stdout) if expected == 0 else p.stderr

    def test_full_cli_roundtrip(self):
        archive = self.root / "備份.zip"
        dest = self.root / "還原"
        scan = self.cli("scan", "--source", self.source)
        self.assertEqual(scan["file_count"], len(self.files))
        for rel in self.excluded:
            self.assertNotIn(rel, inventory(self.source, "full")[0])
        self.assertTrue(self.cli("create", archive, "--source", self.source)["verified"])
        self.assertTrue(self.cli("verify", archive)["verified"])
        self.assertTrue(self.cli("restore", archive, dest)["verified"])
        actual = {p.relative_to(dest).as_posix():p.read_bytes() for p in dest.rglob("*") if p.is_file()}
        self.assertEqual(actual, {k: (v if isinstance(v, bytes) else v.encode()) for k, v in self.files.items()})
        before = archive.read_bytes()
        self.cli("create", archive, "--source", self.source, expected=1)
        self.assertEqual(archive.read_bytes(), before)
        self.cli("restore", archive, dest, expected=1)
        self.assertEqual((dest/"README.md").read_text(), "IWT")
        self.cli("create", self.source/"illegal.zip", "--source", self.source, expected=1)
        self.assertFalse((self.source/"illegal.zip").exists())

    def test_lean(self):
        archive = self.root / "lean.zip"
        target = self.root / "lean"
        snapshot(self.source, archive, "lean")
        restore(archive, target)
        self.assertTrue((target/"game/art/ready.png").is_file())
        self.assertTrue((target/"writing/part1-source.json").is_file())
        self.assertTrue((target/"writing/新草稿.docx").is_file())
        for rel in ("game/art/backdrops/preview.png", "art/a02/props/candidate.png", "art/a02/source/draft.psd"):
            self.assertFalse((target/rel).exists())
        # A full snapshot cannot silently omit the listed candidates.
        with self.assertRaisesRegex(ValueError, "缺少登記檔案"):
            snapshot(target, self.root/"invalid.zip", "full")

    def test_missing_registered_and_unapproved(self):
        (self.source/"game/art/ready.png").unlink()
        with self.assertRaisesRegex(ValueError, "缺少登記檔案"):
            snapshot(self.source, self.root/"missing.zip")
        self.write("game/art/ready.png", b"x")
        self.write("docs/assets.csv", self.files["docs/assets.csv"].replace("ready,已完成", "ready,待審"))
        with self.assertRaisesRegex(ValueError, "引擎素材不符合"):
            snapshot(self.source, self.root/"bad.zip")

    def test_aliases_and_unsafe_names(self):
        for paths in [["docs/a", "docs/A"], ["docs/alpha/a", "docs/Alpha/b"], ["docs/a", "docs/a/b"], ["docs/a", "docs/a"], ["docs/../x"], ["C:/x"], ["docs/con.txt"], ["docs/file.txt."], ["docs\\a"], ["docs//a"], ["docs/a:x"]]:
            with self.subTest(paths=paths), self.assertRaises(ValueError):
                alias_check(paths)
        self.assertFalse(permitted("docs/credentials.json"))
        self.assertFalse(permitted("game/saves/story.json"))
        self.assertFalse(permitted("art/example/.env"))
        self.assertFalse(permitted("other/data.json"))

    def test_symlink_rejected(self):
        outside = self.root/"secret.txt"
        outside.write_text("secret")
        unsafe = self.source/"writing/bad.txt"
        try:
            unsafe.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("symlink unavailable on this system")
        with self.assertRaisesRegex(ValueError, "禁止連結"):
            snapshot(self.source, self.root/"unsafe.zip")
        self.assertFalse((self.root/"unsafe.zip").exists())

    def test_tamper_rejected(self):
        good = self.root/"good.zip"
        snapshot(self.source, good)
        with zipfile.ZipFile(good) as z:
            items = {i.filename:z.read(i) for i in z.infolist()}
        def changed(name, modifier):
            bad = self.root/f"{name}.zip"
            local = dict(items)
            modifier(local)
            with zipfile.ZipFile(bad, "w") as z:
                for path, data in local.items():
                    z.writestr(path, data)
            with self.assertRaises((ValueError, zipfile.BadZipFile)):
                verify(bad)
            dst = self.root/("restore-"+name)
            with self.assertRaises((ValueError, zipfile.BadZipFile)):
                restore(bad, dst)
            self.assertFalse(dst.exists())
        changed("tampered", lambda d:d.update({"game/art/ready.png":b"APPROVED"}))
        changed("traversal", lambda d:d.update({"../evil.txt":b"bad"}))
        changed("extra", lambda d:d.update({"art/extra.png":b"bad"}))
        changed("missing", lambda d:d.pop("README.md"))
        changed("case", lambda d:d.update({"docs/ASSETS.csv":d["docs/assets.csv"]}))
        # A forged symlink with plausible names is rejected before extraction.
        bad = self.root/"link.zip"
        with zipfile.ZipFile(bad, "w") as z:
            for path, data in items.items():
                info = zipfile.ZipInfo(path)
                if path == "README.md":
                    info.create_system = 3
                    info.external_attr = (stat.S_IFLNK | 0o777) << 16
                z.writestr(info, data)
        with self.assertRaisesRegex(ValueError, "非普通檔案"):
            verify(bad)

    def test_platform_wrapper(self):
        if sys.platform == "win32":
            argv = ["cmd", "/d", "/c", str(SCRIPT.parents[1]/"IWT-Backup.cmd")]
        else:
            argv = ["sh", str(WRAPPER)]
        p=subprocess.run([*argv, "scan", "--source", str(self.source)], cwd=self.root, capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertEqual(p.returncode, 0, p.stdout+p.stderr)
        self.assertEqual(json.loads(p.stdout)["file_count"], len(self.files))


if __name__ == "__main__":
    unittest.main(verbosity=2)
