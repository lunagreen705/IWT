"""Run the generated 72-page author-source rehearsal (default: no unintegrated assets)."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from build_rehearsal import ROOT, build


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('sdk',type=Path);parser.add_argument('--source',type=Path,default=ROOT);args=parser.parse_args()
    raw=(ROOT/'editor/opening-reference.js').read_text(encoding='utf8');direction=json.loads(raw.split('window.IWTOpeningReference=',1)[1].strip().removesuffix(';'));logic={'kind':'iwt-story-logic','schema':1,'direction':direction,'flags':[],'lineRules':[],'choiceRules':[]}
    exe=args.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    with tempfile.TemporaryDirectory(prefix='iwt-opening-directed-') as temp:
        root=Path(temp);story=root/'opening.json';story.write_text(json.dumps(logic,ensure_ascii=False),encoding='utf8');project=root/'rehearsal';build(args.source,story,project)
        shutil.copyfile(ROOT/'tools/directed_opening_fixture.rpy',project/'game/test_opening.rpy')
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        for params in [('lint','--error-code'),('test','opening_direction','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(project),*params],cwd=root,env=env,check=True,timeout=120)
        assert '[rpytest] Status: PASSED' in (project/'log.txt').read_text(encoding='utf8',errors='replace')
    print('OK isolated 04-B: actual 72-page rehearsal, shot IDs and silent loop boundaries verified. Production game not tested.')

if __name__=='__main__':main()
