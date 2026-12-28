"""Native optional quality setting removes expensive rendering, not author cue state."""
import argparse,os,subprocess,tempfile
from pathlib import Path
from build_rehearsal import ROOT,build
from test_directed_rehearsal import fixture
TEST='''testcase quality_mode:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_settings"
    click id "ed_performance_pref"
    assert eval (persistent.iwt_directed_performance and not persistent.iwt_directed_reduced and iwt_directed_low_motion())
    click id "ed_settings_back"
    click id "ed_main_start"
    assert screen "iwt_directed_say" timeout 4.0
    assert eval (iwt_directed_scene_light["blur"]==2 and iwt_directed_effective_blur()==0 and iwt_directed_last_transition=="performance")
    assert eval ("nora" in iwt_directed_motions and iwt_directed_motions["nora"]["dx"]==40 and iwt_directed_motions["nora"]["breath"]) timeout 4.0
    assert eval (iwt_logic_flags["met"] and iwt_logic_traces==("vera",))
    click id "ed_menu"
    click id "ed_pause_settings"
    click id "ed_performance_pref"
    assert eval (not persistent.iwt_directed_performance and not iwt_directed_low_motion() and iwt_directed_effective_blur()==2)
    click id "ed_settings_back"
    assert screen "iwt_directed_say" timeout 4.0
    assert eval (iwt_directed_scene_light["blur"]==2 and iwt_directed_motions["nora"]["dx"]==40 and iwt_logic_traces==("vera",))
    click id "ed_next"
    assert eval iwt_directed_page==("start",1) timeout 4.0
'''
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sdk',type=Path);a=p.parse_args();exe=a.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    with tempfile.TemporaryDirectory(prefix='iwt-performance-test-') as t:
        root=Path(t);source=root/'source';story=root/'story.json';fixture(source,story);out=root/'rehearsal';build(source,story,out);(out/'game/test_quality.rpy').write_text(TEST,encoding='utf8')
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        for params in [('lint','--error-code'),('test','quality_mode','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(out),*params],cwd=root,env=env,check=True,timeout=120)
        assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
    print('OK optional native performance mode: visual blur suppressed and restored, motion targets and story state unchanged.')
if __name__=='__main__':main()
