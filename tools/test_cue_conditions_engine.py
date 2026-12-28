"""Silent technical cue fixtures: same-page conditional execution and save/rollback."""
import argparse,json,os,subprocess,tempfile
from pathlib import Path
from build_rehearsal import ROOT,build
from test_directed_rehearsal import fixture
TEST='''testcase conditional_cues:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert screen "iwt_directed_say" timeout 4.0
    assert eval (iwt_directed_loops["ambience"]["asset"]=="amb_sample" and iwt_directed_loops["ambience"]["volume"]==.3)
    assert eval (("cue_sfx0","condition-suppressed") in iwt_directed_log and ("cue_vol","condition-suppressed") in iwt_directed_log) timeout 4.0
    assert eval (iwt_directed_log.count(("cue_sfx0","one-shot"))==0 and iwt_directed_loops["ambience"]["volume"]==.3)
    click id "ed_save"
    assert eval FileLoadable(1) timeout 4.0
    click id "ed_next"
    assert eval (iwt_directed_page==("start",1) and iwt_logic_traces==("vera","mila")) timeout 4.0
    assert eval (iwt_directed_loops["ambience"]["volume"]==.9) timeout 4.0
    keysym "rollback"
    assert eval (iwt_directed_page==("start",0) and iwt_logic_traces==("vera",) and iwt_directed_loops["ambience"]["volume"]==.3) timeout 4.0
    click id "ed_next"
    assert eval (iwt_directed_loops["ambience"]["volume"]==.9)
    click id "ed_load"
    assert eval (iwt_directed_page==("start",0) and iwt_directed_restored and iwt_directed_loops["ambience"]["volume"]==.3 and iwt_logic_traces==("vera",)) timeout 4.0
'''
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sdk',type=Path);a=p.parse_args();exe=a.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    with tempfile.TemporaryDirectory(prefix='iwt-conditional-cues-') as tmp:
        root=Path(tmp);source=root/'source';story=root/'story.json';fixture(source,story)
        js="""const fs=require('node:fs'),L=require(process.argv[1]),T=require(process.argv[2]);const p=JSON.parse(fs.readFileSync(process.argv[3],'utf8')),d=p.direction;c('cue_loop',[{kind:'flag',flag:'met',op:'eq',value:true}]);c('cue_sfx0',[{kind:'trace',actor:'mila',has:true}]);c('cue_vol',[{kind:'flag',flag:'insight',op:'gt',value:0}]);p.lineRules.push({scene:'start',index:1,anchor:L.lineAnchor(p,'start',1),effects:[{kind:'trace',actor:'mila'}]});const next=T.cue(d,'cue_cond_volume','start',1,'audio');next.data={channel:'ambience',action:'volume',asset:'',volume:.9,loop:false,ramp:0};d.cues.push(next);c(next.id,[{kind:'trace',actor:'mila',has:true}]);function c(id,when){(p.cueRules??=[]).push({cue:id,anchor:L.cueAnchor(p,id),when});}fs.writeFileSync(process.argv[3],JSON.stringify(p));"""
        subprocess.run(['node','-e',js,str(ROOT/'editor/story-core.js'),str(ROOT/'editor/timeline-core.js'),str(story)],check=True)
        out=root/'rehearsal';build(source,story,out);(out/'game/test_conditional.rpy').write_text(TEST,encoding='utf8')
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        for params in [('lint','--error-code'),('test','conditional_cues','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(out),*params],cwd=root,env=env,check=True,timeout=120)
        assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
    print('OK native conditional cues: false one-shot suppressed, state-sensitive loop gain, rollback and save/load.')
if __name__=='__main__':main()
