"""Compile the small release allowlist and the separate in-repo storyboard map."""
import argparse
import csv
from pathlib import Path
from check_assets import check_assets

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = {"bg_04b_room", "bg_boiler_view", "bg_corridor", "bg_arch", "cg_clear_window", "bg_threshold"}
ATLAS = {"bg_classroom", "window_card", "ink_rise", "ink_seek", "ink_margin"} | {
    f"{who}_{poses}" for who in ("mila", "vera") for poses in ("01_03", "04_06", "07_08")
}


def mappings(root):
    check_assets(root)
    live, preview = {}, {}
    with (root / "docs/assets.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key, rel = row["id"], row["路徑"]
            if key in PREVIEW and rel.startswith("game/art/backdrops/"):
                preview[key] = rel[5:]
            if row["使用"] != "引擎":
                continue
            if row["審核"] != "已完成":
                raise ValueError(f"{key} 未通過審核，不能列為引擎素材")
            if not rel.startswith(("game/art/", "game/audio/")) or Path(rel).suffix not in {".png", ".webp", ".ogg"}:
                raise ValueError("引擎資源位置或格式不合：" + rel)
            if rel.startswith("game/art/") and (not rel.endswith((".png", ".webp")) or rel.startswith("game/art/backdrops/")):
                raise ValueError("候選圖或非圖像不可直接接入：" + rel)
            if key.startswith(("amb_", "bgm_", "sfx_")):
                expected = f"game/audio/{key.split('_')[0]}/{key}.ogg"
                if rel != expected:
                    raise ValueError("音檔位置應為 " + expected)
            elif key in PREVIEW and rel != f"game/art/stage/{key}.png":
                raise ValueError("正式場景應另交 stage/" + key + ".png")
            elif rel.startswith("game/audio/"):
                raise ValueError("音檔 ID 須以 amb_、bgm_ 或 sfx_ 開頭")
            live[key] = rel[5:]
    for key in ("sheet_w17_old", "sheet_w17_new"):
        if key in live and live[key] != f"art/sheets/{key}.png":
            raise ValueError("圖紙應另交 game/art/sheets/" + key + ".png")
    if ("sheet_w17_old" in live) != ("sheet_w17_new" in live):
        raise ValueError("兩張 W-17 圖紙必須成對接入")
    if ATLAS - live.keys():
        raise ValueError("基礎圖集缺件：" + str(sorted(ATLAS - live.keys())))
    return live, preview


def render(root):
    live, preview = mappings(root)
    lines = ["# 由 tools/build_catalog.py 產生。試鏡目錄只供獨立試演。", "init -3 python:"]
    for name, group in (("iwt_catalog", live), ("iwt_studies_art", preview)):
        lines.append(f"    {name} = {{")
        for key, path in sorted(group.items()):
            lines.append(f"        {key!r}: {path!r},")
        lines.append("    }")
    return "\n".join(lines) + "\n"


def verify_catalog(root):
    text = render(root)
    if (root / "game/catalog.rpy").read_bytes() != text.encode("utf-8"):
        raise ValueError("素材清單已變更，請執行 python3 tools/build_catalog.py")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        verify_catalog(ROOT)
    else:
        (ROOT / "game/catalog.rpy").write_bytes(render(ROOT).encode("utf-8"))
    print("OK game/catalog.rpy")
