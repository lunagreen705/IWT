"""Silent technical audio only: independent player mixers and original cue targets."""
import argparse,os,subprocess,tempfile
from pathlib import Path
from build_rehearsal import ROOT,build
from test_directed_rehearsal import fixture
TEST='''testcase mixer_controls:
    assert screen "main_menu" timeout 4.0
    assert eval persistent.iwt_directed_mixer_setup
    click id "ed_main_settings"
    assert screen "iwt_rehearsal_settings" timeout 4.0
    run Function(preferences.set_volume,"main",.8)
    run Function(preferences.set_volume,"music",.75)
    run Function(preferences.set_volume,"iwt_ambience",.25)
    run Function(preferences.set_volume,"sfx",.4)
    run Function(preferences.set_volume,"iwt_detail",.6)
    assert eval (preferences.get_volume("music")==.75 and preferences.get_volume("iwt_ambience")==.25 and preferences.get_volume("sfx")==.4 and preferences.get_volume("iwt_detail")==.6)
    click id "ed_mute_iwt_ambience"
    assert eval (preferences.get_mute("iwt_ambience") and not preferences.get_mute("music") and not preferences.get_mute("sfx") and not preferences.get_mute("iwt_detail"))
    assert eval preferences.get_volume("iwt_ambience")==.25
    click id "ed_mute_iwt_ambience"
    assert eval (not preferences.get_mute("iwt_ambience") and preferences.get_volume("iwt_ambience")==.25)
    click id "ed_settings_back"
    click id "ed_main_start"
    assert screen "iwt_directed_say" timeout 4.0
    assert eval (renpy.audio.audio.get_channel("iwt_ed_amb").mixer=="iwt_ambience" and renpy.audio.audio.get_channel("iwt_ed_detail").mixer=="iwt_detail")
    assert eval (iwt_directed_loops["ambience"]["volume"]==.6) timeout 4.0
    assert eval (preferences.get_volume("iwt_ambience")==.25 and preferences.get_volume("main")==.8)
    click id "ed_save"
    assert eval FileLoadable(1) timeout 4.0
    click id "ed_menu"
    click id "ed_pause_settings"
    click id "ed_mute_iwt_ambience"
    assert eval (preferences.get_mute("iwt_ambience") and preferences.get_volume("iwt_ambience")==.25)
    click id "ed_settings_back"
    assert screen "iwt_directed_say" timeout 4.0
    assert eval (iwt_directed_loops["ambience"]["volume"]==.6 and renpy.music.get_playing(channel="iwt_ed_amb") is not None)
    click id "ed_load"
    assert eval (iwt_directed_restored and iwt_directed_loops["ambience"]["volume"]==.6 and preferences.get_mute("iwt_ambience")) timeout 4.0
'''
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sdk',type=Path);a=p.parse_args();exe=a.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    with tempfile.TemporaryDirectory(prefix='iwt-mixer-native-') as tmp:
        root=Path(tmp);source=root/'source';story=root/'story.json';fixture(source,story);out=root/'rehearsal';build(source,story,out);(out/'game/test_mixer.rpy').write_text(TEST,encoding='utf8')
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        for params in [('lint','--error-code'),('test','mixer_controls','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(out),*params],cwd=root,env=env,check=True,timeout=120)
        assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
    print('OK native mixer: four mixers, master, independent mute, exact gain retention, cue volume and save/load preserved.')
if __name__=='__main__':main()
