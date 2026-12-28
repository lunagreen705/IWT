"""Build and exercise a private 04-B editor rehearsal PC ZIP, never release."""
import argparse,json,os,shutil,subprocess,tempfile
from pathlib import Path,PurePosixPath
from zipfile import ZipFile
from build_rehearsal import ROOT,build
from studio import command
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sdk',type=Path);p.add_argument('--source',type=Path,default=ROOT);p.add_argument('--pc',type=Path);a=p.parse_args()
    sdk=a.sdk.resolve();raw=(ROOT/'editor/opening-reference.js').read_text(encoding='utf8');direction=json.loads(raw.split('window.IWTOpeningReference=',1)[1].strip().removesuffix(';'))
    logic={'kind':'iwt-story-logic','schema':1,'direction':direction,'flags':[],'lineRules':[],'choiceRules':[]}
    with tempfile.TemporaryDirectory(prefix='iwt-private-rehearsal-pc-') as tmp:
        root=Path(tmp);story=root/'opening.json';story.write_text(json.dumps(logic,ensure_ascii=False),encoding='utf8');project=root/'rehearsal';report=build(a.source,story,project)
        assert not report['preview_assets'] and all(not x['preview_only'] for x in report['asset_copies'])
        package=root/'packages';env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        subprocess.run(command('package',project=project,sdk=sdk,destination=package),cwd=root,env=env,check=True,timeout=300)
        archive,=package.glob('*-pc.zip')
        with ZipFile(archive) as z:
            assert z.testzip() is None
            names=[PurePosixPath(x) for x in z.namelist()];assert all(not x.is_absolute() and '..' not in x.parts for x in names)
            roots={x.parts[0] for x in names};assert len(roots)==1
            files={str(PurePosixPath(*x.parts[1:])) for x in names if len(x.parts)>1 and not str(x).endswith('/')}
            required={'IWTRehearsal.exe','IWTRehearsal.sh','game/draft.rpyc','game/directed_runtime.rpyc','game/rehearsal_ui.rpyc'}
            required|={'game/'+x['media_path'] for x in report['asset_copies']}
            assert required<=files,required-files
            assert not any(x.endswith(('.rpy','.json','.log')) and x.startswith('game/') and not x.startswith('game/cache/') for x in files)
            assert not any(x.startswith(('art/','docs/','tools/','writing/','editor/','tests/','saves/')) or 'rehearsal-report' in x for x in files)
            desktop=root/'desktop';z.extractall(desktop)
        folder,=desktop.iterdir();binary=folder/('IWTRehearsal.exe' if os.name=='nt' else 'IWTRehearsal.sh')
        if os.name!='nt':
            binary.chmod(0o755);(folder/'lib/py3-linux-x86_64/IWTRehearsal').chmod(0o755)
        env['RENPY_PATH_TO_SAVES']=str(root/'pc-saves')
        subprocess.run([str(binary),'.','lint','--error-code'],cwd=folder,env=env,check=True,timeout=120)
        shutil.copyfile(ROOT/'tools/directed_opening_fixture.rpy',folder/'game/test_opening.rpy')
        subprocess.run([str(binary),'.','test','opening_direction','--nopersist','--report-detailed'],cwd=folder,env=env,check=True,timeout=180)
        assert '[rpytest] Status: PASSED' in (folder/'log.txt').read_text(encoding='utf8',errors='replace')
        if a.pc:
            a.pc.mkdir(parents=True,exist_ok=True);dest=a.pc/archive.name
            with archive.open('rb') as inp,dest.open('xb') as out:shutil.copyfileobj(inp,out)
        print('OK private 04-B rehearsal ZIP:',archive.stat().st_size,'bytes; approved assets only, extracted Lint and 72-page test passed.')
if __name__=='__main__':main()
