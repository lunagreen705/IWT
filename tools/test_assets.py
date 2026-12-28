"""Negative controls for the preflight. Only temporary files are modified."""
import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_catalog
from check_assets import FIELDS, check_assets, check_ogg, png_size, ROOT


class AssetTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.folder = Path(work.name)
        (self.folder / "docs").mkdir()
        self.name = "game/art/ink/clear-window.png"
        self.image = self.folder / self.name
        self.image.parent.mkdir(parents=True)
        self.raw = (ROOT / self.name).read_bytes()
        self.image.write_bytes(self.raw)
        self.card = ["window_card", "背景", "已完成", "引擎", self.name, "400x460", "", ""]

    def write(self, *rows):
        with (self.folder / "docs/assets.csv").open("w", newline="", encoding="utf-8") as stream:
            csv.writer(stream).writerows((FIELDS, *rows))

    def test_integrity(self):
        self.write(self.card)
        self.assertEqual(check_assets(self.folder)["引擎"], 1)
        for data in (self.raw[:-1], self.raw[:40] + b"\0\0\0\0" + self.raw[44:]):
            with self.assertRaises(ValueError):
                png_size(data)
        self.card[5] = "400x461"
        self.write(self.card)
        with self.assertRaisesRegex(ValueError, "400x460"):
            check_assets(self.folder)

    def test_only_canonical_paths(self):
        for invalid in ("game/../" + self.name, "./" + self.name, "game/art/absent.png"):
            self.card[4] = invalid
            self.write(self.card)
            with self.assertRaises(ValueError):
                check_assets(self.folder)

    def test_manifest(self):
        for rows in ([], [self.card, self.card], [self.card, ["test_card"] + self.card[1:]]):
            self.write(*rows)
            with self.assertRaises(ValueError):
                check_assets(self.folder)

    def test_release_filter(self):
        with patch.object(build_catalog, "ATLAS", {"window_card"}):
            self.write(self.card)
            self.assertEqual(build_catalog.mappings(self.folder), ({"window_card": self.name[5:]}, {}))
            self.card[2] = "需修正"
            self.write(self.card)
            with self.assertRaisesRegex(ValueError, "未通過審核"):
                build_catalog.mappings(self.folder)

    def test_ogg(self):
        for data in (b"", b"OggS" + bytes(80), self.raw):
            with self.assertRaises(ValueError):
                check_ogg(data, "48kHz")


if __name__ == "__main__":
    unittest.main()
