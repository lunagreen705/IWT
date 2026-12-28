"""Small transparent W-17 test plates. No image library needed on the SDK host."""
import struct
import zlib


def sheet_png(*, revised=False):
    width, height = 1114, 300
    # A zero filter byte precedes each RGBA row. Keep the plates distinguishable
    # from each other and from the built-in line art in the rendered frame.
    rows = [bytearray(1 + width * 4) for _ in range(height)]
    ink = bytes.fromhex("a4e8f0ff" if revised else "f8b890ff")

    def line(x, y, w, h):
        for row in rows[y:y + h]:
            row[1 + 4 * x:1 + 4 * (x + w)] = ink * w

    for y in (49, 55, 237, 250):
        line(39, y, 1036, 2)
    for i in range(7):
        if revised and i == 4:
            continue
        left = 85 + 144 * i
        for x in (left, left + 41, left + 82):
            line(x, 82, 2, 136)
        for y in (82, 123, 216):
            line(left, y, 84, 2)
        line(left - 5, 221, 94, 2)

    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload
                + struct.pack(">I", zlib.crc32(kind + payload)))

    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b""))
