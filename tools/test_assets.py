"""Negative controls for the preflight. Only temporary files are modified."""
import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zlib

import build_catalog
from check_assets import FIELDS, check_assets, check_ogg, png_size, ROOT
from sheet_fixture import sheet_png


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

    @patch.object(build_catalog, "ATLAS", {"window_card"})
    def test_sheet_release(self):
        sheets = []
        for key in ("sheet_w17_old", "sheet_w17_new"):
            name = f"game/art/sheets/{key}.png"
            path = self.folder / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(sheet_png(revised=key == "sheet_w17_new"))
            sheets.append([key, "道具", "已完成", "引擎", name, "1114x300", "", ""])
        self.write(self.card, *sheets)
        expected = {row[0]: row[4][5:] for row in (self.card, *sheets)}
        self.assertEqual(build_catalog.mappings(self.folder), (expected, {}))
        for row in sheets:
            with self.subTest(sheet=row[0]):
                row[3] = "待接入"
                self.write(self.card, *sheets)
                with self.assertRaisesRegex(ValueError, "必須成對接入"):
                    build_catalog.mappings(self.folder)
                row[3] = "引擎"
        sheets[1][2] = "待審"
        self.write(self.card, *sheets)
        with self.assertRaisesRegex(ValueError, "sheet_w17_new 未通過審核"):
            build_catalog.mappings(self.folder)

    def test_sheet_format(self):
        # Match the manifest to each file so the W-17 rule itself rejects it.
        self.card[0] = "sheet_w17_old"
        self.write(self.card)
        with self.assertRaisesRegex(ValueError, "W-17 需"):
            check_assets(self.folder)
        data = bytearray(sheet_png())
        data[25] = 2  # RGB header, with a valid IHDR checksum.
        data[29:33] = zlib.crc32(data[12:29]).to_bytes(4, "big")
        self.image.write_bytes(data)
        self.card[5] = "1114x300"
        self.write(self.card)
        with self.assertRaisesRegex(ValueError, "W-17 需"):
            check_assets(self.folder)

    def test_ogg(self):
        for data in (b"", b"OggS" + bytes(80), self.raw):
            with self.assertRaises(ValueError):
                check_ogg(data, "48kHz")


if __name__ == "__main__":
    unittest.main()
