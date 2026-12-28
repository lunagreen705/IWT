"""Run Ren'Py in an isolated project, optionally building a clean PC zip."""
import argparse
import csv
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

from build_opening import ROOT
from check_assets import check_assets
from check_runtime import table
from fonts import NAME

# Only these game modules and resource folders belong in the prototype.
MODULES = "audio expressions ink lamp_ui menu opening script search stage state stein traces".split()


def resources():
    check_assets(ROOT)
    paths = {"game/fonts/Noto-OFL.txt", "game/fonts/" + NAME}
    with (ROOT / "docs/assets.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["使用"] != "引擎":
                continue
            path = row["路徑"]
            if not path.startswith(("game/art/", "game/audio/")) or Path(path).suffix.lower() not in {
                    ".png", ".webp", ".ogg"} or ".." in Path(path).parts:
                raise ValueError("請核對引擎素材 " + path)
            paths.add(path)
    return paths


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
    stage(project, assets)
    blank = root / "silence.ogg"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i",
                    "anullsrc=r=48000:cl=stereo", "-t", "5", "-c:a", "libvorbis", blank],
                   check=True, timeout=30)
    for music, room, shots in table("audio.rpy", "iwt_cues").values():
        for asset in (music, room, *shots):
            if asset:
                path = project / "game/audio" / asset.split("_")[0] / (asset + ".ogg")
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(blank, path)
    shutil.copyfile(ROOT / "tools/audio_tests.rpy", project / "game/audio_tests.rpy")
    return project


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

        def run(*params):
            subprocess.run([exe, *params], cwd=root, env=env, check=True, timeout=240)

        run(project, "lint", "--error-code")
        if args.pc:
            packages = root / "packages"
            run(sdk / "launcher", "distribute", project, "--package", "pc",
                "--no-update", "--destination", packages)
            archive, = packages.glob("*-pc.zip")
            check_package(archive, assets)
        # The test cases are added only after packaging and use temporary saves.
        shutil.copyfile(ROOT / "tools/engine_tests.rpy", project / "game/engine_tests.rpy")
        run(project, "test", "--nopersist", "--report-detailed")
        shutil.copyfile(ROOT / "tools/resume_tests.rpy", project / "game/resume_tests.rpy")
        run(project, "test", "iwt_reopen", "--nopersist", "--report-detailed")
        if args.audio:
            env["RENPY_PATH_TO_SAVES"] = str(root / "audio-saves")
            run(stage_audio(root, assets), "test", "--nopersist", "--report-detailed")
        if args.screens:
            shutil.copytree(project / "tests/screenshots", args.screens)
        if args.pc:
            args.pc.mkdir(parents=True, exist_ok=True)
            dest = args.pc / archive.name
            with archive.open("rb") as source, dest.open("xb") as output:
                shutil.copyfileobj(source, output)
            print(dest)


if __name__ == "__main__":
    main()
