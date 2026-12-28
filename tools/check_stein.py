"""Verify the retained cast labels, relationships and reusable dual-sprite frame."""
from build_opening import ROOT


def check_stein(check):
    def read(path):
        return (ROOT / path).read_text(encoding="utf-8")

    bio = read("docs/stein.md")
    script = read("game/script.rpy")
    ui = read("game/lamp_ui.rpy")
    for key, n, name, code, record in [
            ("classmate", 2, "維拉", "V.STEIN", "STEIN, VERA"),
            ("sister", 3, "米拉", "M.STEIN", "STEIN, MILA")]:
        check(f"{name}・史坦因" in bio and f"{code} / {record}" in bio, record)
        check(f'define {key}_name = "{name}"' in script and code in ui, key + " in game")
    for pair in ("02 × 03", "02 × 01", "03 × 01"):
        check(pair in bio, pair)
    check("use iwt_stein_frame" in ui and "screen lamp_pair" in ui, "host controls")
    check(script.count("ctc=iwt_stein_turn") == 2, "both hosts need a turn marker")
    print("OK Stein sisters, three relationships, dual sprites and host frames")
