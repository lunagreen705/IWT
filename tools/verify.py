"""Offline consistency checks. For engine-specific syntax use the Ren'Py launcher."""
from pathlib import Path
from hashlib import sha256
import argparse
import ast
import json
import re
import shutil
import sys
import subprocess
import textwrap
from check_handoff import verify_handoff
from check_ink import check_ink
from check_stein import check_stein
from check_runtime import check_runtime
from check_traces import check_traces
from build_catalog import verify_catalog
from fonts import NAME, FULL, FONTDIRS, original
from build_opening import ROOT, TARGET, passages, render
from build_editor_opening import TARGET as EDITOR_OPENING, render as render_editor_opening


def check(value, hint):
    if not value:
        raise SystemExit("FAIL " + str(hint))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_project(base=None):
    try:
        verify_handoff(ROOT, base)
    except (FileNotFoundError, ValueError) as exc:
        raise SystemExit(f"FAIL {exc}") from None
    check(TARGET.read_bytes() == render().encode("utf-8"), "opening.rpy")
    check(EDITOR_OPENING.read_bytes() == render_editor_opening().encode("utf-8"), "editor/opening-reference.js")
    subprocess.run([sys.executable, str(ROOT / "tools/test_part1.py")], cwd=ROOT, check=True)
    # Zero-AI production workflow checks are standard-library and do not use a model.
    for tool, args in (
        ("build_part1_bindings.py", ["--check"]),
        ("part1_author.py", ["build", "--check"]),
        ("test_part1_bindings.py", []),
        ("test_part1_ui.py", []),
        ("verify_dos010_reference.py", []),
        ("test_part1_performance.py", []),
        ("test_part1_stage_fx.py", []),
        ("test_part1_vfx_cues.py", []),
        ("test_part1_vfx_completion.py", []),
        ("test_part1_release.py", []),
        ("test_part1_author.py", []),
        ("test_asset_intake.py", []),
        ("test_asset_adoption.py", []),
        ("test_part1_quality.py", []),
        ("test_project_backup.py", []),
        ("test_part1_offline.py", []),
        ("test_production_center.py", []),
    ):
        subprocess.run([sys.executable, str(ROOT / "tools" / tool), *args], cwd=ROOT, check=True)
    chunks = passages()
    check(chunks and max(map(len, chunks)) <= 110, "opening length")
    print("Opening lines:", len(chunks))
    archive = json.loads((ROOT / "tools/archive.json").read_text(encoding="utf-8"))
    check(len(archive) == 4, "archive count")
    fullsha = sha256(original()).hexdigest()
    compactsha = (ROOT / "vendor/noto/subset.sha256").read_text().strip()
    for folder in FONTDIRS:
        check(digest(folder / NAME) in (FULL, compactsha), folder)
    # 0.1–0.4 were removed from the working tree; verify the immutable snapshot.
    # A shallow checkout cannot read the old files, but the manifest and current font remain checked.
    legacy = "1494fce7387a2dc367c2dd8861c357328771592a"
    try:
        historic = subprocess.run(["git", "cat-file", "-e", legacy + "^{commit}"], cwd=ROOT,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    except FileNotFoundError:
        historic = False
    for name, report in archive.items():
        check(re.fullmatch(r"[0-9a-f]{64}", report["archive_sha256"]), name)
        for rel, expected in report["files"].items():
            check(re.fullmatch(r"[0-9a-f]{64}", expected) and rel.startswith("Lamplight")
                  and ".." not in Path(rel).parts, rel)
            if rel.endswith("/" + NAME):
                check(fullsha == expected, rel)
            elif historic:
                actual = sha256(subprocess.check_output(
                    ["git", "show", legacy + ":renpy/" + rel], cwd=ROOT)).hexdigest()
                check(actual == expected, rel)
        print("OK historical manifest", name, len(report["files"]))
    if not historic:
        print("SKIP historical byte comparison: immutable Git snapshot not present in this checkout")
    game = ROOT / "game"
    for src in game.glob("*.rpy"):
        text = src.read_text(encoding="utf-8")
        for rel in re.findall(r'"((?:fonts|art)/[^"]+)"', text):
            check((game / rel).is_file(), rel)
        for ln in text.splitlines():
            if ln.startswith(("define ", "default ", "image ")):
                ast.parse(ln.split(" = ", 1)[1], mode="eval")
            if ln.strip().startswith("$ "):
                ast.parse(ln.strip()[2:])
    ui = (game / "lamp_ui.rpy").read_text(encoding="utf-8")
    block = textwrap.dedent(ui.split("init python:")[1].split("\nscreen ", 1)[0])
    from check_expressions import check_expressions
    check_expressions(game, block)
    check_ink(check)
    check('iwt_duo' not in (game / 'menu.rpy').read_text(encoding='utf-8') and not (game / 'art/ink/margin.png').exists(), 'retired seven-line trial')
    check_stein(check)
    check_runtime(check)
    check_traces(check)
    verify_catalog(ROOT)
    from check_source_import import verify_source_import
    verify_source_import(ROOT)
    from check_character_art import check_character_art
    check_character_art(ROOT)
    for doc in [*ROOT.rglob("*.md"), *ROOT.glob("web/*.html")]:
        src = doc.read_text(encoding="utf-8")
        for match in re.findall(r'(?:\]\(|src="|href=")([^)"]+)(?:\)|")', src):
            if "://" not in match:
                check((doc.parent / match.split("#")[0]).exists(), str(doc) + " / " + match)
    if shutil.which("node"):
        subprocess.run(["node", str(ROOT / "art/test_source_preview.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_editor.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_asset_editor.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_timeline_editor.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_dialogue_layers.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_continuity.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_route_performance.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_checkpoints.cjs")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/test_save_compat.py")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/test_native_checkpoint.py")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/test_fx_geometry.py")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/test_sprite_variant_review.py")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_visual_editor.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_audio_editor.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_story_editor.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_localization.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_workspace.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_workspace_recovery.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_manuscript.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_v6_manuscript.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_interaction.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_evidence.cjs")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/build_glass_geometry.py"), "--check"], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_glass.cjs")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/test_workflow.py")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/test_chapter_review.py")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_mask.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_cue_conditions.cjs")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/build_editor_profiles.py"), "--check"], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_approved_profiles.cjs")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/test_adoption_audit.py")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/browser_suite.py"), "--list"], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_graph_editor.cjs")], cwd=ROOT, check=True)
        subprocess.run(["node", str(ROOT / "tools/test_character_editor.cjs")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/test_studio.py")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/test_local_launcher.py")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/test_directed_rehearsal.py")], cwd=ROOT, check=True)
        subprocess.run([sys.executable, str(ROOT / "tools/test_alpha_cache.py")], cwd=ROOT, check=True)
    else:
        print("SKIP IWT Editor Node regression: Node not installed")
    print("Sister expression thumbnails, local links, asset references OK")
    print("Distinct PNG files:", len({digest(p) for p in ROOT.rglob("*.png")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="本次變更前的 Git 提交，用來比對交接摘要")
    check_project(parser.parse_args().base)
