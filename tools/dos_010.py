"""Immutable selected DOS 0.10 prologue; source JS is parsed as data only.

The 0.11 author manuscript remains the canonical archive and cue-ID spine. The
director selected the older 72-page text from A's DOS trial. Existing exact
approved cue identities are migrated to the corresponding original page.
"""
from pathlib import Path
from hashlib import sha256
import json

ROOT = Path(__file__).resolve().parents[1]
OPENING_PATH = Path("writing/dos-010-opening.json")
AUTO = object()
SOURCE = {
    "legacyRef": "9c42a04ffe85f09c544426d363b06101260f0df9",
    "legacyBlob": "51e2ab814f1081564c69d0fe7e1e443615ab78d0",
    "zipSha256": "374a13f2b14f97b5eec9173c59676bac428b592bfba8010fac46d4a6cbe948a8",
    "sourceJsSha256": "41c5d20264e8c990d8bf9568b4b20023d3e10f413e03e678aae0321344bacd6c",
    "pagesSha256": "bf2d3bcdfeeffa8ebb1f2307f8c61179dfc923583cb603dee50ee340f9029ce1",
}
SPINE_SHA = "5b12b32757fe999618d363db2fe31a050be7774f9221adc0bf0a6954033d8b61"
PROLOGUE = "prologue_terminal_04b"
CH1 = "ch01_accidental_catch"
CH1_FRAME = "# 主場框切換：06 A.WEBER 暖橙框線浮現"
CH1_AMBER = "奧蕾莉亞［顯色：暖橙］  「檔案科的小姐，既然我們碰巧在這個時間點撞上了，要不要乾脆上閣樓陪我喝杯違禁紅茶，順便拆開妳這份天上掉下來的戰利品？」"
PAGE_FX = {28: "rise", 47: "seek"}
# One-based immutable direction-block ordinal intervals. Page 73 is the
# non-narrative transition after the 72nd authored page, not a 73rd page.
PAGE_SPINE = {1: (1, 6), 8: (7, 9), 20: (10, 15), 38: (16, 19),
              54: (20, 24), 68: (25, 30), 72: (31, 31), 73: (32, 33)}
HALL_CUE = "cue_8d48b0b55f6198d05b02a66eaba3e20f"
BELL_CUE = "cue_e2d67a54b63abaafa2192a1efef01440"
CAPSULE_CUE = "cue_54b0a95237652f5002753cc6e416448f"
DOOR_CUE = "cue_f68da7d10b5650584eaf3514ffa7069e"
ROLL_CUE = "cue_2dd08363f598689e630dba63039942bb"

def digest_sequence(value):
    return sha256(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()

def load_opening(root=ROOT):
    """Return exact selected 72-page data; absent fixtures use archived pipeline."""
    path = Path(root) / OPENING_PATH
    if not path.exists():
        return None
    return validate_opening(json.loads(path.read_text(encoding="utf-8")))

def validate_opening(value):
    if (not isinstance(value, dict) or set(value) != {"schema", "source", "pages"}
            or value["schema"] != 1 or value["source"] != SOURCE):
        raise ValueError("DOS 0.10 來源識別不符；不得混入其他序章")
    pages = value["pages"]
    if (not isinstance(pages, list) or len(pages) != 72 or any(not isinstance(x, str) for x in pages)
            or digest_sequence(pages) != SOURCE["pagesSha256"]):
        raise ValueError("DOS 0.10 的 72 頁與核定原文不符")
    return value

def resolved_opening(opening=AUTO):
    return load_opening() if opening is AUTO else (validate_opening(opening) if opening is not None else None)

def directions(chapter):
    """Never execute source text: existing allowlisted cue compiler owns it."""
    if chapter["id"] != PROLOGUE:
        raise ValueError("DOS 0.10 僅能替換指定序章")
    spine = [b["text"] for b in chapter["blocks"] if b["kind"] == "direction"]
    if len(spine) != 33 or digest_sequence(spine) != SPINE_SHA:
        raise ValueError("序章演出備忘已變動；須重新核對 DOS 0.10 的逐頁映射")
    return {page: spine[start-1:end] for page, (start, end) in PAGE_SPINE.items()}

def paired_capsule(bindings):
    return bindings.get(BELL_CUE) == "sfx_bell" and bindings.get(CAPSULE_CUE) == "sfx_capsule"

def paired_door(bindings):
    return bindings.get(DOOR_CUE) == "sfx_door_swing_sudden" and bindings.get(ROLL_CUE) == "sfx_capsule_roll"

def hall_reuse(bindings):
    # Exact A ZIP art/archive_door.png and art/open.png are byte-identical to
    # this specific approved original asset. A fixture/candidate ID must not
    # trigger the continuity reuse.
    return bindings.get(HALL_CUE) == "bg_old_wing_archive_hall"
