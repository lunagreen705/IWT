"""Rebuild the existing DUO30 revision with the shipped Ren'Py statement IDs."""
from hashlib import sha256
from pathlib import Path
import argparse
import shutil
from zipfile import ZipFile

from build import build
from test_engine import MODULES
from timing import prepare

BASE_ZIP = "4b64572ba9beed90ca0fbfc42c6997cef93ba37a2cfcb12158dcd199f8438884"
REVISION = "4b45039a81fcdd4ac9da79db90d749514b45f2daef37c77d619d25e0459fb311"


def rebuild(media, project, baseline):
    # Compiled scripts contain executable data. Accept only the verified build.
    with baseline.open("rb") as stream:
        digest = sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
        if digest.hexdigest() != BASE_ZIP:
            raise ValueError("請提供原 DUO30 發行 ZIP，請勿重新壓縮。")
        with ZipFile(stream) as package:
            build(media, project)
            script = (project / "game/part1_reading.rpy").read_text(encoding="utf8")
            if f'define iwt_part1_save_revision = "{REVISION}"' not in script:
                raise ValueError("生成版本已變，不能沿用此基準，請另驗新版本。")
            prepare(project)
            old = project / "old-game"
            old.mkdir()
            for name in MODULES:
                compiled = name + ".rpyc"
                with package.open("IWT-0.11-DUO30-pc/game/" + compiled) as src:
                    with (old / compiled).open("xb") as dest:
                        shutil.copyfileobj(src, dest)
    print("DUO30 old-game", len(MODULES), "modules")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("media", "project", "baseline"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    rebuild(args.media, args.project, args.baseline)
