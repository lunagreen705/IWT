"""Lint/test the generated non-canon B21 logic in a separate Ren'Py 8.6.2 project."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('sdk',type=Path);args=parser.parse_args();sdk=args.sdk.resolve();exe=sdk/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    if not exe.is_file():raise SystemExit('Ren’Py SDK executable not found')
    with tempfile.TemporaryDirectory(prefix='iwt-logic-') as temp:
        root=Path(temp);project=root/'LogicFixture';game=project/'game';game.mkdir(parents=True)
        subprocess.run(['node',str(ROOT/'tools/test_story_editor.cjs'),'--fixture',str(game/'draft.rpy')],check=True)
        shutil.copyfile(ROOT/'tools/story_engine_fixture.rpy',game/'test_harness.rpy')
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):
            env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        def run(*params):
            subprocess.run([str(exe),str(project),*params],cwd=root,env=env,check=True,timeout=120)
            if params[0]=='test':
                log=(project/'log.txt').read_text(encoding='utf8',errors='replace')
                if '[rpytest] Status: PASSED' not in log:raise RuntimeError('Ren’Py test has no PASSED record')
        run('lint','--error-code')
        run('test','logic_route','--nopersist','--report-detailed')
        run('test','logic_reopen','--nopersist','--report-detailed')
    print('OK B21 Ren’Py: Lint, native conditional route, tone, flags, traces, rollback, save and separate-process load.')

if __name__=='__main__':main()
