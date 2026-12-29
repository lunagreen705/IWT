"""Native portable checkpoint export and author-confirmed revised build replay."""
import argparse,json,os,shutil,subprocess,tempfile
from pathlib import Path
from build_rehearsal import ROOT,build
from studio import command
EXPORT='''testcase export_portable:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    click id "ed_next"
    assert screen "choice" timeout 4.0
    click "Follow"
    assert eval (iwt_directed_page==("end",0) and iwt_logic_flags["met"] and iwt_logic_traces==("vera",)) timeout 4.0
    click id "ed_menu"
    click id "ed_export_checkpoint"
    assert eval (iwt_directed_last_checkpoint is not None) timeout 4.0
'''
RESUME='''testcase resume_portable:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert screen "iwt_directed_say" timeout 4.0
    assert eval (iwt_directed_page==("finish",1) and iwt_logic_flags["met"] and iwt_logic_traces==("vera",) and iwt_directed_restored)
    assert eval (len(iwt_directed_route)==1 and iwt_directed_route[0]["scene"]=="opening" and iwt_directed_route[0]["target"]=="finish")
    assert eval iwt_directed_resume_target is None
'''
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sdk',type=Path,nargs='?');a=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='iwt-native-checkpoint-') as t:
        root=Path(t);source=root/'source';(source/'game').mkdir(parents=True);(source/'docs').mkdir();shutil.copyfile(ROOT/'game/trace_art.rpy',source/'game/trace_art.rpy')
        (source/'docs/assets.csv').write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\n',encoding='utf8')
        subprocess.run(['node',str(ROOT/'tools/test_checkpoints.cjs'),str(root)],check=True);original=root/'first';build(source,root/'start.json',original)
        checkpoint=root/'checkpoint.json';env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        def native(out,case,code):
            exe=a.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh');(out/'game/test_checkpoint.rpy').write_text(code,encoding='utf8')
            for args in [('lint','--error-code'),('test',case,'--nopersist','--report-detailed')]:subprocess.run([str(exe),str(out),*args],cwd=root,env=env,check=True,timeout=120)
            assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
        if a.sdk:
            native(original,'export_portable',EXPORT);files=list(root.rglob('iwt-checkpoint-*.json'));assert len(files)==1,files;checkpoint=files[0]
            generated=json.loads(checkpoint.read_text(encoding='utf8'));assert generated['scene']=='end' and generated['route'][0]['text']=='Follow' and generated['state']['flags']['met']
        try:build(source,root/'revised.json',root/'blocked',resume_checkpoint=checkpoint)
        except subprocess.CalledProcessError:pass
        else:raise AssertionError('changed page must require confirmation')
        out=root/'resume';report=build(source,root/'revised.json',out,resume_checkpoint=checkpoint,accept_revised_page=True)
        assert report['resume_only'] and report['resume_checkpoint_sha256'];draft=(out/'game/draft.rpy').read_text(encoding='utf8')
        assert 'iwt_directed_replay_page("opening", 0)' in draft and 'jump iwt_logic_page_finish_1' in draft and 'iwt_directed_resume_target = ("finish", 1)' in draft
        assert not list(out.rglob('*.json'))==[] and not list(out.rglob('checkpoint.json'))
        fake=root/'sdk';fake.mkdir();(fake/('renpy.exe' if os.name=='nt' else 'renpy.sh')).touch()
        try:command('package',project=out,sdk=fake,destination=root/'pack')
        except ValueError as e:assert '私人路線' in str(e)
        else:raise AssertionError('private resume project packaged')
        if a.sdk:native(out,'resume_portable',RESUME)
    print('OK native portable checkpoint: explicit revision acceptance, private resume-only output, route replay, packaging refused; '+('native export and resume passed.' if a.sdk else 'native execution requires SDK.'))
if __name__=='__main__':main()
