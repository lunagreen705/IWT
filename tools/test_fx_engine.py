"""Native isolation smoke test: actual displayed rain/snow/grain/anomaly paths."""
import argparse,json,os,shutil,subprocess,tempfile
from pathlib import Path
from build_rehearsal import ROOT,build

TEST='''testcase effect_ticks:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert eval (iwt_directed_effect["mode"]=="rain" and renpy.showing("iwt_directed_fx")) timeout 4.0
    click id "ed_next"
    assert eval (iwt_directed_effect["mode"]=="snow" and renpy.showing("iwt_directed_fx")) timeout 4.0
    click id "ed_next"
    assert eval (iwt_directed_effect["mode"]=="grain" and renpy.showing("iwt_directed_fx") and iwt_fx_delay("grain",0,False,220)==.125) timeout 4.0
    click id "ed_next"
    assert eval (iwt_directed_effect["mode"]=="anomaly" and renpy.showing("iwt_directed_fx") and iwt_fx_delay("anomaly",0,False,6)==.5) timeout 4.0
    click id "ed_next"
    assert eval (iwt_directed_effect["mode"]=="off" and not renpy.showing("iwt_directed_fx")) timeout 4.0
'''
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sdk',type=Path);a=p.parse_args();exe=a.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    with tempfile.TemporaryDirectory(prefix='iwt-fx-native-') as t:
        root=Path(t);source=root/'source';(source/'docs').mkdir(parents=True);(source/'game').mkdir();shutil.copyfile(ROOT/'game/trace_art.rpy',source/'game/trace_art.rpy')
        (source/'docs/assets.csv').write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\n',encoding='utf8')
        modes=['rain','snow','grain','anomaly','off'];lines=[{'speaker':'narrator','text':'Technical '+m} for m in modes]
        script={'schema':1,'title':'NON-CANON FX','entry':'start','scenes':[{'id':'start','title':'FX','lines':lines,'choices':[],'next':''}]}
        direction={'kind':'iwt-direction','schema':1,'script':script,'compositions':[],'cues':[{'id':'fx_'+m,'scene':'start','line':i,'anchor':lines[i],'at':0,'type':'effect','data':{'mode':m,'intensity':0 if m=='off' else .7}} for i,m in enumerate(modes)]}
        story=root/'story.json';story.write_text(json.dumps({'kind':'iwt-story-logic','schema':1,'direction':direction,'flags':[],'lineRules':[],'choiceRules':[]}),encoding='utf8')
        out=root/'rehearsal';build(source,story,out);(out/'game/test_effects.rpy').write_text(TEST,encoding='utf8')
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        for params in [('lint','--error-code'),('test','effect_ticks','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(out),*params],cwd=root,env=env,check=True,timeout=120)
        assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
    print('OK native rain/snow/grain/anomaly draw and off transitions.')
if __name__=='__main__':main()
