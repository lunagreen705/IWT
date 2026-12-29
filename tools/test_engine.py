"""Run Ren'Py in an isolated project, optionally building a clean PC zip."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

from build_opening import ROOT
from build_catalog import mappings, verify_catalog
from check_runtime import table
from check_assets import check_ogg
from fonts import NAME
from sheet_fixture import sheet_png

# Only these game modules and resource folders belong in the prototype.
MODULES = "archive audio cast catalog character_art_data character_art expressions ink inquiry lamp_ui media memories menu opening part1_dos part1_performance part1_reading part1_stage_fx part1_ui reading rehearsal script search stage state stein trace_art traces".split()


def resources():
    verify_catalog(ROOT)
    paths = {"game/fonts/Noto-OFL.txt", "game/fonts/" + NAME}
    return paths | {"game/" + path for path in mappings(ROOT)[0].values()}


def stage(project, assets):
    game = project / "game"
    game.mkdir(parents=True)
    for name in MODULES:
        shutil.copyfile(ROOT / "game" / (name + ".rpy"), game / (name + ".rpy"))
    for path in sorted(assets):
        dest = project / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, dest)


def check_package(path, assets):
    with ZipFile(path) as zf:
        damaged = zf.testzip()
        if damaged:
            raise ValueError("ZIP 損壞 " + damaged)
        files = {name.split("/", 1)[-1] for name in zf.namelist()}
        required = assets | {"IWT.exe", "IWT.sh", "renpy/LICENSE.txt"}
        required.update("game/" + name + ".rpyc" for name in MODULES)
        if required - files:
            raise ValueError(f"缺少 {required - files}")
        for name in files:
            if name.startswith(("local/", "tools/", "docs/", "writing/", "web/", "vendor/", "art/", "renpy/Lamplight")):
                raise ValueError("發行版夾帶開發資料 " + name)
            if name.startswith("game/") and not name.endswith("/") and name not in required and not (
                    name.startswith("game/cache/") or name == "game/script_version.txt"):
                raise ValueError("發行版夾帶內部資料 " + name)


def stage_audio(root, assets):
    # Use separate copies even when the production sound files exist.
    project = root / "audio-test"
    stage(project, assets | {"game/" + path for path in mappings(ROOT)[1].values()})
    blank = root / "silence.ogg"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i",
                    "anullsrc=r=48000:cl=stereo", "-t", "5", "-c:a", "libvorbis", blank],
                   check=True, timeout=30)
    check_ogg(blank.read_bytes(), "立體聲")
    test_media = {}
    for music, room, shots in table("audio.rpy", "iwt_cues").values():
        for asset in (music, room, *shots):
            if asset:
                path = project / "game/audio" / asset.split("_")[0] / (asset + ".ogg")
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(blank, path)
                test_media[asset] = path.relative_to(project / "game").as_posix()
    (project / "game/fixture.rpy").write_text("init python:\n    iwt_catalog.update(" + repr(test_media) + ")\n", encoding="utf-8")
    shutil.copyfile(ROOT / "tools/audio_tests.rpy", project / "game/audio_tests.rpy")
    return project


def stage_sheets(project, assets, present):
    # Register both paths even for missing files, so iwt_media must check
    # loadability. Never let a future approved plate fill a deliberate gap.
    paths = {key: f"art/sheets/{key}.png" for key in ("sheet_w17_old", "sheet_w17_new")}
    stage(project, assets - {"game/" + path for path in paths.values()})
    game = project / "game"
    for key, available in zip(paths, present):
        if available:
            path = game / paths[key]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(sheet_png(revised=key == "sheet_w17_new"))
    (game / "fixture.rpy").write_text(
        f"init python:\n    iwt_catalog.update({paths!r})\n    iwt_sheet_expected = {present!r}\n",
        encoding="utf-8")
    add_tests(project, "sheet_tests", "sheet_pixels")


def add_tests(project, *names):
    for name in names:
        shutil.copyfile(ROOT / "tools" / (name + ".rpy"), project / "game" / (name + ".rpy"))


def unpack(archive, root):
    dest = root / "desktop"
    with ZipFile(archive) as zf:
        zf.extractall(dest)
    desktop, = dest.iterdir()
    binary = desktop / ("IWT.exe" if os.name == "nt" else "IWT.sh")
    if os.name != "nt":
        binary.chmod(0o755)
        (desktop / "lib/py3-linux-x86_64/IWT").chmod(0o755)
    return desktop, binary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sdk", type=Path, help="Ren’Py SDK directory")
    parser.add_argument("--pc", type=Path, help="destination directory for the PC zip")
    parser.add_argument("--screens", type=Path, help="new directory for test screenshots")
    parser.add_argument("--audio", action="store_true", help="test playback with temporary silent OGGs (needs ffmpeg)")
    args = parser.parse_args()
    sdk = args.sdk.resolve()
    exe = sdk / ("renpy.exe" if os.name == "nt" else "renpy.sh")
    with tempfile.TemporaryDirectory(prefix="iwt-") as tmp:
        root = Path(tmp)
        project = root / "IWT"
        assets = resources()
        stage(project, assets)
        env = dict(os.environ, RENPY_PATH_TO_SAVES=str(root / "saves"))
        if os.name != "nt" and not (env.get("DISPLAY") or env.get("WAYLAND_DISPLAY")):
            env.setdefault("SDL_VIDEO_DRIVER", "offscreen")
            env.setdefault("SDL_AUDIO_DRIVER", "dummy")

        def run(*params, binary=exe, directory=root):
            print("IWT | start", binary, *params, flush=True)
            # The GUI launchers on Windows write the test report only to log.txt.
            report = directory / params[0] / "log.txt"
            is_test = len(params) > 1 and params[1] == "test"
            if is_test and report.is_file():
                report.unlink()  # Require fresh evidence for this exact test process.
            try:
                process = subprocess.run([binary, *params], cwd=directory, env=env, timeout=300)
            except subprocess.TimeoutExpired:
                if report.is_file():
                    print("\n".join(report.read_text(encoding="utf-8", errors="replace").splitlines()[-120:]), flush=True)
                raise
            if report.is_file() and (is_test or process.returncode or os.name == "nt"):
                rows = report.read_text(encoding="utf-8", errors="replace").splitlines()
                if process.returncode:
                    print("\n".join(rows[-100:]), flush=True)
                elif os.name == "nt":
                    print("\n".join(row for row in rows if row.startswith((
                        "[rpytest] Assertions", "[rpytest] Status", "IWT | physical", "IWT | display"))), flush=True)
                if is_test and not process.returncode and not any("[rpytest] Status: PASSED" in row for row in rows):
                    raise RuntimeError("Ren’Py 測試未產生通過紀錄")
            elif is_test:
                raise RuntimeError("缺少 Ren’Py 測試紀錄")
            process.check_returncode()

        def test(folder, *cases, **kwargs):
            run(folder, "test", *cases, "--nopersist", "--report-detailed", **kwargs)

        run(project, "lint", "--error-code")
        if args.pc:
            packages = root / "packages"
            run(sdk / "launcher", "distribute", project, "--package", "pc",
                "--no-update", "--destination", packages)
            archive, = packages.glob("*-pc.zip")
            check_package(archive, assets)
        # Never package the test scripts, original candidate art, logs or fixtures.
        add_tests(project, "engine_tests", "review_tests")
        test(project)
        add_tests(project, "part1_tests", "part1_performance_tests")
        # Match the independent first-part RC launcher: each UI/route QA
        # starts from its own save directory; only the explicit save/reopen pair shares one.
        for case in ("ui_rc", "dos_vfx", "environment_vfx", "extended_vfx", "extended_vfx_reopen", "performance_w17", "a", "b"):
            env["RENPY_PATH_TO_SAVES"] = str(root / ("part1-" + case.removesuffix("_reopen") + "-saves"))
            test(project, "iwt_part1_" + case)
        env["RENPY_PATH_TO_SAVES"] = str(root / "part1-saves")
        test(project, "iwt_part1_save_route")
        test(project, "iwt_part1_reopen_route")
        env["RENPY_PATH_TO_SAVES"] = str(root / "saves")
        add_tests(project, "resume_tests")
        test(project, "iwt_reopen")

        controls = root / "controls"
        stage(controls, assets)
        env["RENPY_PATH_TO_SAVES"] = str(root / "controls-saves")
        add_tests(controls, "cast_tests", "cue_tests", "display_tests", "inquiry_tests", "reader_tests", "character_art_tests")
        test(controls)
        previews = mappings(ROOT)[1]
        camera = root / "camera"
        stage(camera, assets | {"game/" + path for path in previews.values()})
        env["RENPY_PATH_TO_SAVES"] = str(root / "camera-saves")
        (camera / "art").mkdir()
        shutil.copyfile(ROOT / "art/dos-cast.svg", camera / "art/dos-cast.svg")
        add_tests(camera, "camera_tests", "cast_tests")
        test(camera)

        sizing = root / "resize"
        stage(sizing, assets)
        env["RENPY_PATH_TO_SAVES"] = str(root / "display-saves")
        add_tests(sizing, "resize_probe")
        run(sizing)
        for filename in ("preferences.png", "iwt_overlay.png"):
            if not (sizing / filename).is_file():
                raise RuntimeError("未完成視窗縮放驗證 " + filename)

        if args.audio:
            env["RENPY_PATH_TO_SAVES"] = str(root / "audio-saves")
            test(stage_audio(root, assets))
        sheets = {
            "pair": (True, True), "old-only": (True, False),
            "new-only": (False, True), "neither": (False, False),
        }
        for name, present in sheets.items():
            folder = root / "sheets" / name
            stage_sheets(folder, assets, present)
            env["RENPY_PATH_TO_SAVES"] = str(folder / "saves")
            test(folder)
        if args.screens:
            shutil.copytree(project / "tests/screenshots", args.screens)
            for other in (controls, camera):
                shutil.copytree(other / "tests/screenshots", args.screens / other.name)
            for name in sheets:
                shutil.copytree(root / "sheets" / name / "tests/screenshots", args.screens / "sheets" / name)
            for filename in ("preferences.png", "iwt_overlay.png"):
                shutil.copyfile(sizing / filename, args.screens / filename)
        if args.pc:
            # Exercise the shipped launcher in an extracted copy, in two processes.
            desktop, binary = unpack(archive, root)
            env["RENPY_PATH_TO_SAVES"] = str(root / "pc-saves")
            run(".", "lint", "--error-code", binary=binary, directory=desktop)
            add_tests(desktop, "engine_tests", "review_tests")
            test(".", binary=binary, directory=desktop)
            add_tests(desktop, "resume_tests")
            test(".", "iwt_reopen", binary=binary, directory=desktop)
            add_tests(desktop, "part1_tests", "part1_performance_tests")
            for case in ("ui_rc", "dos_vfx", "environment_vfx", "extended_vfx", "extended_vfx_reopen", "performance_w17"):
                env["RENPY_PATH_TO_SAVES"] = str(root / ("pc-part1-" + case.removesuffix("_reopen") + "-saves"))
                test(".", "iwt_part1_" + case, binary=binary, directory=desktop)
            env["RENPY_PATH_TO_SAVES"] = str(root / "pc-part1-saves")
            test(".", "iwt_part1_save_route", binary=binary, directory=desktop)
            test(".", "iwt_part1_reopen_route", binary=binary, directory=desktop)
            args.pc.mkdir(parents=True, exist_ok=True)
            dest = args.pc / archive.name
            with archive.open("rb") as source, dest.open("xb") as output:
                shutil.copyfileobj(source, output)
            print(dest)


if __name__ == "__main__":
    main()
