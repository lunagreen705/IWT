"""Validate active DUO30 and run the former 13-chapter suite on its own templates."""
from pathlib import Path
import shutil, subprocess, sys, tempfile, re
from check_handoff import verify_handoff

ROOT = Path(__file__).resolve().parents[1]

def check_project(base=None):
    verify_handoff(ROOT, base)
    game = ROOT / "game"
    menu = (game / "menu.rpy").read_text(encoding="utf8")
    story = (game / "script.rpy").read_text(encoding="utf8")
    assert re.search(r'textbutton "新遊戲".*action Start\(\)', menu)
    assert 'label start:\n    jump iwt_part1_reading' in story
    assert 'IWT-QA-53024348650-1-4b45039a81fcdd4a' in story
    for p in game.glob("*.rpy"):
        assert not re.search('試玩|排演|試讀|PRIVATE REVIEW|NOT YET RELEASED',p.read_text(encoding='utf8')),p
    subprocess.run([sys.executable, "tools/duet/check.py"],cwd=ROOT,check=True)
    subprocess.run([sys.executable, "tools/duet/test_offline.py"],cwd=ROOT,check=True)
    # The editor tests generate the old game. Never let them write into the live game.
    with tempfile.TemporaryDirectory() as folder:
        tmp=Path(folder)/"legacy"
        def ignore(path, names):
            skip={".git","__pycache__","node_modules",".venv"}
            if Path(path)==ROOT:skip.update({"local","dist","build"})
            if Path(path)==game:skip.update({"duet","saves","cache"})
            return skip.intersection(names)
        shutil.copytree(ROOT,tmp,ignore=ignore)
        for src in (ROOT/"tools/duet/legacy").glob("*.txt"):
            shutil.copyfile(src,tmp/"game"/(src.stem+".rpy"))
        subprocess.run([sys.executable,"tools/verify_legacy.py"],cwd=tmp,check=True)

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--base")
    check_project(parser.parse_args().base)
