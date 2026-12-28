"""Use exact approved window card and original IwtGlass in native timeline save/rollback."""
import argparse,json,os,shutil,subprocess,tempfile,hashlib
from pathlib import Path
from build_rehearsal import ROOT,build
from test_directed_rehearsal import fixture
TEST='''testcase glass_direction:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert eval (iwt_directed_glass["show"] and renpy.showing("iwt_directed_glass_panel") and iwt_logic_traces == ("vera",)) timeout 4.0
    screenshot "vera-glass"
    click id "ed_save"
    assert eval FileLoadable(1) timeout 4.0
    click id "ed_next"
    assert eval (iwt_directed_page == ("start",1) and renpy.showing("iwt_directed_glass_panel") and iwt_logic_traces == ("vera","mila")) timeout 4.0
    screenshot "both-glass"
    click id "ed_next"
    assert screen "choice" timeout 4.0
    click "Guess next"
    assert eval (iwt_directed_page == ("end",0) and not iwt_directed_glass["show"] and not renpy.showing("iwt_directed_glass_panel")) timeout 4.0
    click id "ed_load"
    assert eval (iwt_directed_page == ("start",0) and renpy.showing("iwt_directed_glass_panel") and iwt_logic_traces == ("vera",)) timeout 4.0
    click id "ed_next"
    assert eval (iwt_logic_traces == ("vera","mila") and renpy.showing("iwt_directed_glass_panel"))
    keysym "rollback"
    assert eval (iwt_directed_page == ("start",0) and iwt_logic_traces == ("vera",) and renpy.showing("iwt_directed_glass_panel")) timeout 4.0
'''
MISSING='''testcase missing_glass:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert eval (iwt_directed_glass["show"] and not renpy.showing("iwt_directed_glass_panel") and iwt_logic_traces == ("vera",)) timeout 4.0
'''
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sdk',type=Path);p.add_argument('--card',type=Path,default=ROOT/'game/art/ink/clear-window.png');p.add_argument('--screens',type=Path);a=p.parse_args();exe=a.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    with tempfile.TemporaryDirectory(prefix='iwt-glass-native-') as tmp:
        root=Path(tmp);source=root/'source';story=root/'story.json';fixture(source,story)
        dest=source/'game/art/ink/clear-window.png';dest.parent.mkdir();shutil.copyfile(a.card,dest)
        catalog=source/'docs/assets.csv';catalog.write_text(catalog.read_text(encoding='utf8')+'window_card,扉頁,已完成,引擎,game/art/ink/clear-window.png,400x460,測試,approved original\n',encoding='utf8')
        js="""const fs=require('node:fs'),L=require(process.argv[1]),T=require(process.argv[2]);const p=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));const show=T.cue(p.direction,'glass_show','start',0,'glass'),hide=T.cue(p.direction,'glass_hide','end',0,'glass');hide.data.show=false;p.direction.cues.push(show,hide);p.lineRules.push({scene:'start',index:1,anchor:L.lineAnchor(p,'start',1),effects:[{kind:'trace',actor:'mila'}]});fs.writeFileSync(process.argv[3],JSON.stringify(p));"""
        subprocess.run(['node','-e',js,str(ROOT/'editor/story-core.js'),str(ROOT/'editor/timeline-core.js'),str(story)],check=True)
        out=root/'rehearsal';report=build(source,story,out);assert any(x['id']=='window_card' and not x['preview_only'] for x in report['asset_copies'])
        (out/'game/test_glass.rpy').write_text(TEST,encoding='utf8')
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        for params in [('lint','--error-code'),('test','glass_direction','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(out),*params],cwd=root,env=env,check=True,timeout=120)
        assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
        if a.screens:shutil.copytree(out/'tests/screenshots',a.screens)
        catalog.write_text(catalog.read_text(encoding='utf8').replace('window_card,扉頁,已完成,引擎','window_card,扉頁,已完成,待接入'),encoding='utf8')
        missing=root/'missing';report=build(source,story,missing);assert not any(x['id']=='window_card' for x in report['asset_copies'])
        (missing/'game/test_missing_glass.rpy').write_text(MISSING,encoding='utf8');env['RENPY_PATH_TO_SAVES']=str(root/'missing-saves')
        for params in [('lint','--error-code'),('test','missing_glass','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(missing),*params],cwd=root,env=env,check=True,timeout=120)
        assert '[rpytest] Status: PASSED' in (missing/'log.txt').read_text(encoding='utf8',errors='replace')

    b=a.card.read_bytes();print('OK native glass: original card',hashlib.sha1(('blob %d\0'%len(b)).encode()+b).hexdigest(),'show/hide, exact original trace geometry, save/load and rollback.')
if __name__=='__main__':main()
