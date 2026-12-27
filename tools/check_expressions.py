"""Check the eight poses per sister using only the standard library."""
import ast
import struct


def check_expressions(game, block):
    assignments = {stmt.targets[0].id: ast.literal_eval(stmt.value)
                   for stmt in ast.parse(block).body if isinstance(stmt, ast.Assign)}
    sheets = assignments["lamp_art"]
    labels = assignments["lamp_expressions"]
    if len(labels) != 8 or len(set(labels)) != 8:
        raise ValueError("Expected eight distinct expressions")
    for key, base in (("classmate", "scarf"), ("sister", "book")):
        atlas = sheets[key]
        if len(atlas) != 3:
            raise ValueError(key + " must use three sheets")
        count = 0
        for item, suffix, size, amount in zip(atlas, ("", "_04_06", "_07_08"),
                                               (512, 512, 627), (3, 3, 2)):
            name, width, portraits = item
            if name != f"art/{base}{suffix}.png" or width != size or len(portraits) != amount:
                raise ValueError("Unexpected frame layout: " + name)
            with (game / name).open("rb") as stream:
                header = stream.read(26)
            if (header[:8] != b"\x89PNG\r\n\x1a\n" or header[25] != 6 or
                    struct.unpack(">II", header[16:24]) != (size * amount, size * 2)):
                raise ValueError("Unexpected RGBA PNG size: " + name)
            for x, y, side in portraits:
                if min(x, y) < 0 or side <= 0 or x + side > size or y + side > size * 2:
                    raise ValueError("Portrait outside pose: " + name)
                count += 1
        if count != len(labels):
            raise ValueError("Pose count mismatch for " + key)
        print("OK", key, count, "poses and portrait boxes")
