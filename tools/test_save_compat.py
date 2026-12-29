"""Identical generated runtime may reuse a native namespace; changed runtime may not."""
import argparse,json,os,shutil,subprocess,tempfile
from pathlib import Path
from build_rehearsal import ROOT,build
SAVE='''testcase save_compatible:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    click id "ed_next"
    assert screen "choice" timeout 4.0
    click "Follow"
    assert eval (iwt_directed_page==("end",0) and iwt_logic_flags["met"] and iwt_logic_traces==("vera",)) timeout 4.0
    click id "ed_save"
    assert eval FileLoadable(1) timeout 4.0
'''
LOAD='''testcase load_compatible:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert eval FileLoadable(1) timeout 4.0
    click id "ed_load"
    assert eval (iwt_directed_page==("end",0) and iwt_logic_flags["met"] and iwt_logic_traces==("vera",)) timeout 4.0
'''
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sdk',type=Path,nargs='?');a=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='iwt-save-compat-') as t:
        root=Path(t);source=root/'source';(source/'game').mkdir(parents=True);(source/'docs').mkdir();shutil.copyfile(ROOT/'game/trace_art.rpy',source/'game/trace_art.rpy')
        (source/'docs/assets.csv').write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\n',encoding='utf8')
        subprocess.run(['node',str(ROOT/'tools/test_checkpoints.cjs'),str(root)],check=True)
        old=root/'start.json';story=json.loads(old.read_text());same=root/'same.json';same.write_text(json.dumps(story,indent=2),encoding='utf8')
        a1=build(source,old,root/'first');a2=build(source,same,root/'second')
        assert a1['story_sha256']!=a2['story_sha256'] and a1['native_save_namespace']==a2['native_save_namespace']
        a3=build(source,root/'revised.json',root/'changed');assert a3['native_save_namespace']!=a1['native_save_namespace']
        a4=build(source,same,root/'preview',True);assert a4['native_save_namespace']!=a2['native_save_namespace']
        if a.sdk:
            exe=a.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
            env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
            if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
            for name,code,case in [('first',SAVE,'save_compatible'),('second',LOAD,'load_compatible')]:
                out=root/name;(out/'game/test_compat.rpy').write_text(code,encoding='utf8')
                subprocess.run([str(exe),str(out),'test',case,'--nopersist','--report-detailed'],cwd=root,env=env,check=True,timeout=120)
                assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
    print('OK native compatibility namespace: same generated build, changed story and preview separated; '+('real cross-build save/load passed.' if a.sdk else 'native execution requires SDK.'))
if __name__=='__main__':main()
