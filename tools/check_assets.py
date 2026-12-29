"""Preflight the shared art/audio inventory without loading Ren'Py."""
import csv
import re
import zlib
import xml.etree.ElementTree as ET
import struct
import io
import wave
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = "id,類別,審核,使用,路徑,規格,場景或事件,備註".split(",")
MEDIA = {".png", ".webp", ".jpg", ".jpeg", ".svg", ".mp4", ".wav", ".ogg", ".flac", ".mp3", ".psd"}


def png_size(data):
    if not data.startswith(b"\x89PNG\r\n\x1a\n") or data[12:16] != b"IHDR":
        raise ValueError("PNG 檔頭錯誤")
    pos, size, pixels = 8, None, False
    while pos + 12 <= len(data):
        length, kind = struct.unpack_from(">I4s", data, pos)
        end = pos + 8 + length
        if end + 4 > len(data) or zlib.crc32(data[pos+4:end]) != struct.unpack_from(">I", data, end)[0]:
            raise ValueError("PNG 區塊或 CRC 錯誤")
        if kind == b"IHDR":
            if length != 13 or size:
                raise ValueError("PNG IHDR 異常")
            size = struct.unpack_from(">II", data, pos + 8)
        if kind == b"IDAT" and length:
            pixels = True
        pos = end + 4
        if kind == b"IEND" and length == 0 and pos == len(data) and pixels:
            return size
    raise ValueError("PNG 缺影像資料或結尾")


def webp_size(data):
    if (len(data) < 30 or data[:4] != b"RIFF" or data[8:12] != b"WEBP"
            or int.from_bytes(data[4:8], "little") + 8 != len(data)):
        raise ValueError("WebP 檔頭或檔長錯誤")
    if data[12:16] == b"VP8X":
        return tuple(1 + int.from_bytes(data[i:i+3], "little") for i in (24, 27))
    if data[12:16] == b"VP8 " and data[23:26] == b"\x9d\x01\x2a":
        return tuple(n & 0x3fff for n in struct.unpack_from("<HH", data, 26))
    if data[12:16] == b"VP8L" and data[20] == 47:
        number = int.from_bytes(data[21:25], "little")
        return (number & 0x3fff) + 1, ((number >> 14) & 0x3fff) + 1
    raise ValueError("無法讀取 WebP 尺寸")


def check_ogg(data, spec):
    if len(data) < 28 or data[:5] != b"OggS\x00" or not data[5] & 2:
        raise ValueError("OGG 起始頁錯誤")
    packet = 27 + data[26]
    if (len(data) < packet + 30 or data[27] < 30 or data[packet:packet+11] != b"\x01vorbis\0\0\0\0"
            or not data[packet + 29] & 1):
        raise ValueError("非 Vorbis I 或不完整的音訊標頭")
    channels, rate = struct.unpack_from("<BI", data, packet + 11)
    expected = 1 if "單聲道" in spec else (2 if "立體聲" in spec else None)
    if rate != 48000 or channels not in (1, 2) or (expected and channels != expected):
        raise ValueError(f"聲道或採樣率不符 {channels}ch / {rate} Hz")
    last = data.rfind(b"OggS")
    if last <= packet or last + 27 > len(data) or not data[last + 5] & 4:
        raise ValueError("OGG 缺結尾頁")
    pos = last + 27
    count = data[last + 26]
    if pos + count + sum(data[pos:pos+count]) != len(data):
        raise ValueError("OGG 結尾頁不完整")


def check_media(path, row):
    data, ext, spec = path.read_bytes(), path.suffix.lower(), row["規格"]
    size = None
    if ext == ".png":
        size = png_size(data)
    elif ext == ".webp":
        size = webp_size(data)
    elif ext == ".svg":
        node = ET.fromstring(data)
        size = tuple(int(node.get(axis, 0)) for axis in ("width", "height"))
    elif ext == ".mp4":
        if len(data) < 24 or data[4:8] != b"ftyp":
            raise ValueError("MP4 檔頭錯誤")
    elif ext == ".ogg":
        check_ogg(data, spec)
    elif ext == ".wav":
        try:
            with wave.open(io.BytesIO(data)) as stream:
                channels, rate, bits = stream.getnchannels(), stream.getframerate(), stream.getsampwidth()*8
                expected = 1 if "單聲道" in spec else (2 if "立體聲" in spec else channels)
                frames = stream.getnframes()
                if (channels not in (1, 2) or channels != expected or rate != 48000 or bits != 24
                        or not frames or len(stream.readframes(frames)) != frames * channels * (bits//8)):
                    raise ValueError("WAV 母帶聲道、格式或長度不符")
        except (wave.Error, EOFError) as exc:
            raise ValueError("WAV 母帶無法讀取") from exc
    elif ext == ".psd":
        if len(data) < 26 or data[:6] != b"8BPS\x00\x01":
            raise ValueError("PSD 檔頭錯誤")
        channels, height, width, depth, mode = struct.unpack_from(">HIIHH", data, 12)
        if (channels, depth, mode) != (4, 8, 3):
            raise ValueError("PSD 需 8-bit RGBA")
        size = width, height
    elif ext not in MEDIA or not data:
        raise ValueError("空檔或不支援的格式")
    if size:
        actual = "%dx%d" % size
        if min(size) < 1 or spec.split(" ")[0] != actual:
            raise ValueError("實際尺寸 " + actual)
    if row["id"] in {"sheet_w17_old", "sheet_w17_new"}:
        if ext != ".png" or size != (1114, 300) or data[25] != 6:
            raise ValueError("W-17 需 1114x300 RGBA PNG")


def check_assets(root):
    root = root.resolve()
    folded = set()
    ids, listed, counts = set(), set(), Counter()
    with (root / "docs/assets.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        if rows.fieldnames != FIELDS:
            raise ValueError("請核對清單欄名與順序")
        for row in rows:
            line = f"第 {rows.line_num} 行"
            if None in row or None in row.values():
                raise ValueError(f"{line} 欄數不符")
            key, state, use, rel = (row[k] for k in ("id", "審核", "使用", "路徑"))
            if not re.fullmatch(r"[a-z][a-z0-9_]*", key) or key in ids:
                raise ValueError(f"{line} ID 重複或格式錯誤 {key}")
            ids.add(key)
            if state not in {"待審", "已完成", "需修正", "尚未製作"} or use not in {"引擎", "網頁", "參考", "待接入"}:
                raise ValueError(f"{line} 請核對審核與使用狀態")
            counts[use] += 1
            if state == "尚未製作":
                if rel or use != "待接入":
                    raise ValueError(f"{line} 未製作項目應留空路徑並列為待接入")
                continue
            path = root / rel
            if (not rel or "\\" in rel or Path(rel).is_absolute() or ".." in Path(rel).parts
                    or rel != Path(rel).as_posix() or not path.resolve().is_relative_to(root)
                    or not path.is_file()):
                raise ValueError(f"{line} 找不到倉庫內的檔案 {rel}")
            if rel.casefold() in folded:
                raise ValueError(f"{line} 路徑重複 {rel}")
            folded.add(rel.casefold())
            listed.add(rel)
            try:
                check_media(path, row)
            except (ET.ParseError, struct.error, ValueError) as exc:
                raise ValueError(f"{line} {rel} {exc}") from None
    files = {p.relative_to(root).as_posix() for folder in ("game/art", "game/audio", "art")
             for p in (root / folder).rglob("*") if p.is_file() and p.suffix.lower() in MEDIA}
    if files - listed:
        raise ValueError("清單漏列 " + ", ".join(sorted(files - listed)))
    return counts


if __name__ == "__main__":
    try:
        counts = check_assets(ROOT)
    except (csv.Error, OSError, ValueError) as exc:
        raise SystemExit(f"FAIL docs/assets.csv {exc}") from None
    print("OK docs/assets.csv", sum(counts.values()), dict(counts))
