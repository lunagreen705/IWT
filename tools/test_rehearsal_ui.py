"""Native isolated UI, history, slot paging, settings and approved review test."""
import argparse,json,os,shutil,subprocess,tempfile
from pathlib import Path
from build_rehearsal import ROOT,build
from test_directed_rehearsal import fixture
TEST='''testcase rehearsal_ui:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert screen "iwt_directed_say" timeout 4.0
    click id "ed_history"
    assert screen "iwt_rehearsal_history" timeout 4.0
    assert text "Read first."
    click id "ed_history_back"
    assert screen "iwt_directed_say" timeout 4.0
    click id "ed_menu"
    assert screen "iwt_rehearsal_pause" timeout 4.0
    click id "ed_pause_settings"
    assert screen "iwt_rehearsal_settings" timeout 4.0
    click id "ed_large_text"
    assert eval persistent.iwt_directed_large_text
    click id "ed_reduce_pref"
    assert eval persistent.iwt_directed_reduced
    click id "ed_settings_back"
    assert screen "iwt_directed_say" timeout 4.0
    click id "ed_menu"
    click id "ed_pause_save"
    assert screen "iwt_rehearsal_storage" timeout 4.0
    click id "ed_slot_2"
    assert eval FileLoadable(2,page=1) timeout 4.0
    click id "ed_slot_2"
    assert screen "confirm" timeout 4.0
    click id "ed_confirm_no"
    click id "ed_storage_back"
    assert screen "iwt_directed_say" timeout 4.0
    click id "ed_next"
    assert eval (("start",0) in persistent.iwt_directed_seen_lines and ("start",1) not in persistent.iwt_directed_seen_lines)
    assert eval ("test_comp" in persistent.iwt_directed_seen_cg and "music_test" in persistent.iwt_directed_seen_music)
    run MainMenu(confirm=False,save=False)
    assert screen "main_menu" timeout 4.0
    click id "ed_main_review"
    assert screen "iwt_rehearsal_review" timeout 4.0
    click id "ed_review_scene_start"
    assert screen "iwt_rehearsal_review_lines" timeout 4.0
    assert text "Read first."
    assert not text "Choose next."
    click id "ed_review_back"
    assert screen "iwt_rehearsal_review" timeout 4.0
    click id "ed_review_cg_test_comp"
    assert screen "iwt_rehearsal_review_cg" timeout 4.0
    keysym "game_menu"
    assert screen "iwt_rehearsal_review" timeout 4.0
    click id "ed_review_music_music_test"
    assert eval (renpy.music.get_playing(channel="iwt_ed_review") is not None) timeout 4.0
    click id "ed_review_stop"
    assert eval (renpy.music.get_playing(channel="iwt_ed_review") is None) timeout 4.0
    click id "ed_review_exit"
'''
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('sdk',type=Path);args=parser.parse_args();exe=args.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    with tempfile.TemporaryDirectory(prefix='iwt-ui-test-') as temp:
        root=Path(temp);source=root/'source';story=root/'story.json';fixture(source,story)
        path=source/'docs/assets.csv';data=path.read_text().replace('bg_sample,背景,','bg_sample,事件圖,');data+='music_test,原創配樂,已完成,引擎,game/audio/music.wav,PCM,測試,靜音測試\n';path.write_text(data);shutil.copyfile(source/'game/audio/loop.wav',source/'game/audio/music.wav')
        obj=json.loads(story.read_text());d=obj['direction'];line=d['script']['scenes'][0]['lines'][0];d['cues'].append({'id':'cue_music','scene':'start','line':0,'anchor':line,'at':0,'type':'audio','data':{'channel':'music','action':'play','asset':'music_test','loop':True,'volume':.2}});story.write_text(json.dumps(obj,ensure_ascii=False));out=root/'rehearsal';build(source,story,out);(out/'game/test_ui.rpy').write_text(TEST,encoding='utf8')
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        for params in [('lint','--error-code'),('test','rehearsal_ui','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(out),*params],cwd=root,env=env,check=True,timeout=120)
        assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
    print('OK native rehearsal UI: history, accessibility settings, six-slot storage/confirm, main menu, read-only visited lines/CG/music.')
if __name__=='__main__':main()
