"""Exercise translated copy with real Ren'Py routing, cues, display names and review."""
import argparse,json,os,subprocess,tempfile
from pathlib import Path
from build_rehearsal import ROOT,build
from test_directed_rehearsal import fixture
TEST='''testcase localized_story:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert screen "iwt_directed_say" timeout 4.0
    assert text "Localized opening." timeout 4.0
    assert eval (iwt_directed_page == ("start",0) and iwt_directed_comp == "test_comp" and iwt_directed_loops["ambience"]["asset"] == "amb_sample")
    click id "ed_next"
    assert text "Localized decision." timeout 4.0
    assert eval (iwt_logic_nora.name == "Esther" and renpy.get_widget("iwt_directed_say","who") is not None)
    assert eval (iwt_directed_page == ("start",1) and iwt_logic_flags["met"] and "vera" in iwt_logic_traces)
    click id "ed_next"
    assert screen "choice" timeout 4.0
    assert text "Localized tone."
    assert not text "Localized ordinary."
    click "Localized tone."
    assert eval (iwt_directed_page == ("end",0) and iwt_logic_flags["insight"] == 2 and iwt_logic_traces == ("vera","mila")) timeout 4.0
    assert text "Localized ending."
    assert eval (iwt_directed_review_lines[("start",1)] == ("Esther","Localized decision."))
    click id "ed_save"
    assert eval FileLoadable(1)
    click id "ed_next"
'''
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('sdk',type=Path);args=parser.parse_args();exe=args.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    with tempfile.TemporaryDirectory(prefix='iwt-localization-native-') as tmp:
        root=Path(tmp);source=root/'source';original=root/'original.json';fixture(source,original);old=original.read_bytes();translated=root/'translated.json'
        code="""const fs=require('node:fs'),T=require(process.argv[1]);const p=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),t=T.create(p,'en-US'),values={'line:start:0':'Localized opening.','line:start:1':'Localized decision.','line:end:0':'Localized ending.','cast:nora':'Esther','choice:start:0':'Localized ordinary.','tone:start:0:vera':'Localized tone.'};for(const r of t.entries)r.translation=values[r.key]||r.source;fs.writeFileSync(process.argv[3],JSON.stringify(T.apply(p,t)));"""
        subprocess.run(['node','-e',code,str(ROOT/'editor/localization-core.js'),str(original),str(translated)],check=True);assert original.read_bytes()==old
        out=root/'rehearsal';report=build(source,translated,out);assert report['localization']=='en-US';(out/'game/test_localized.rpy').write_text(TEST,encoding='utf8')
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        for params in [('lint','--error-code'),('test','localized_story','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(out),*params],cwd=root,env=env,check=True,timeout=120)
        assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
    print('OK native localized story: same flags, cue positions, tone route, display name and save.')
if __name__=='__main__':main()
