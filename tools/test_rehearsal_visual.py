"""Native long text, large type, overflow scroll and many-branch layout regression."""
import argparse,json,os,shutil,subprocess,tempfile
from pathlib import Path
from build_rehearsal import ROOT,build
from test_directed_rehearsal import fixture
TEST='''testcase long_reading:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_settings"
    click id "ed_large_text"
    assert eval persistent.iwt_directed_large_text
    run Preference("text speed",0)
    click id "ed_settings_back"
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert screen "iwt_directed_say" timeout 4.0
    assert eval (iwt_directed_panel_height("Short.",False,True)==188)
    assert eval (renpy.get_widget("iwt_directed_say",iwt_directed_scroll_id()).yadjustment.range > 0) timeout 4.0
    assert eval (renpy.get_widget("iwt_directed_say",iwt_directed_scroll_id()).yadjustment.value == 0)
    screenshot "long-top"
    run Function(lambda: renpy.get_widget("iwt_directed_say",iwt_directed_scroll_id()).yadjustment.change(renpy.get_widget("iwt_directed_say",iwt_directed_scroll_id()).yadjustment.range))
    assert eval (renpy.get_widget("iwt_directed_say",iwt_directed_scroll_id()).yadjustment.value == renpy.get_widget("iwt_directed_say",iwt_directed_scroll_id()).yadjustment.range)
    screenshot "long-bottom"
    click id "ed_next"
    assert eval (iwt_directed_page == ("start",1)) timeout 4.0
    assert eval (renpy.get_widget("iwt_directed_say",iwt_directed_scroll_id()).yadjustment.value == 0)
    assert text "Choose next."
    screenshot "short"
    click id "ed_next"
    assert screen "choice" timeout 4.0
    assert eval (renpy.get_widget("choice","ed_choice_scroll").yadjustment.range > 0) timeout 4.0
    screenshot "choices-top"
    run Function(lambda: renpy.get_widget("choice","ed_choice_scroll").yadjustment.change(renpy.get_widget("choice","ed_choice_scroll").yadjustment.range))
    assert eval (renpy.get_widget("choice","ed_choice_scroll").yadjustment.value == renpy.get_widget("choice","ed_choice_scroll").yadjustment.range)
    screenshot "choices-bottom"
    click "Last option."
    assert eval (iwt_directed_page == ("end",0)) timeout 4.0
    click id "ed_next"
'''
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('sdk',type=Path);ap.add_argument('--screens',type=Path);args=ap.parse_args();exe=args.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    with tempfile.TemporaryDirectory(prefix='iwt-long-visual-') as tmp:
        root=Path(tmp);source=root/'source';story=root/'story.json';fixture(source,story)
        font=ROOT/'game/fonts'
        if (font/'NotoSansMonoCJKtc-Regular.otf').is_file() and (font/'Noto-OFL.txt').is_file():shutil.copytree(font,source/'game/fonts')
        obj=json.loads(story.read_text(encoding='utf8'));d=obj['direction'];s=d['script']['scenes'][0];s['lines'][0]['text']='\n'.join('Technical test paragraph %02d. Long reading text 測試段落，確認捲動而非裁掉文字。' % i for i in range(45))+'\nLAST VISIBLE LINE.'
        for cue in d['cues']:
            if cue['scene']=='start' and cue['line']==0:cue['anchor']=dict(s['lines'][0])
        for rule in obj['lineRules']:
            if rule['scene']=='start' and rule['index']==0:rule['anchor']=dict(s['lines'][0])
        s['choices'] += [{'text':'Long choice %02d: '%i+('A translated sentence needs enough width to read before deciding. '*4),'target':'end'} for i in range(10)]+[{'text':'Last option.','target':'end'}]
        story.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf8')
        out=root/'rehearsal';build(source,story,out);(out/'game/test_visual.rpy').write_text(TEST,encoding='utf8')
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        for params in [('lint','--error-code'),('test','long_reading','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(out),*params],cwd=root,env=env,check=True,timeout=120)
        assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
        screens=out/'tests/screenshots'
        assert all((screens/(n+'.png')).is_file() for n in ('long-top','long-bottom','short','choices-top','choices-bottom'))
        if args.screens:shutil.copytree(screens,args.screens)
    print('OK long-reading visual: 45 paragraphs, large text, real scroll range/end, next-page reset, many long choices, final branch.')
if __name__=='__main__':main()
