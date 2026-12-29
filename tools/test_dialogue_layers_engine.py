"""Isolated native Ren'Py validation of independent dialogue layers."""
import argparse,os,subprocess,tempfile,shutil
from pathlib import Path
from build_rehearsal import ROOT,build
TEST='''testcase dialogue_layers:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert screen "iwt_directed_say" timeout 4.0
    assert eval (iwt_directed_page==("start",0) and iwt_directed_host=="vera" and iwt_directed_line_color=="#ffb46f" and iwt_logic_traces==())
    click id "ed_next"
    assert eval (iwt_directed_page==("start",1) and iwt_directed_host=="vera" and iwt_directed_line_color=="#ffffff" and iwt_logic_traces==("vera",)) timeout 4.0
    click id "ed_save"
    assert eval FileLoadable(1) timeout 4.0
    click id "ed_next"
    assert eval (iwt_directed_page==("start",2) and iwt_directed_host=="aurelia" and iwt_directed_line_color=="#c387ff" and iwt_logic_traces==("vera",)) timeout 4.0
    keysym "rollback"
    assert eval (iwt_directed_page==("start",1) and iwt_directed_host=="vera" and iwt_directed_line_color=="#ffffff" and iwt_logic_traces==("vera",)) timeout 4.0
    click id "ed_next"
    assert eval iwt_directed_host=="aurelia" timeout 4.0
    click id "ed_load"
    assert eval (iwt_directed_page==("start",1) and iwt_directed_host=="vera" and iwt_directed_line_color=="#ffffff" and iwt_logic_traces==("vera",)) timeout 4.0
    click id "ed_next"
    click id "ed_next"
    assert eval (iwt_directed_page==("second",0) and iwt_directed_host=="nora" and iwt_directed_line_color=="#ffffff" and iwt_logic_traces==("vera",)) timeout 4.0
'''
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sdk',type=Path);a=p.parse_args();exe=a.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    with tempfile.TemporaryDirectory(prefix='iwt-dialogue-test-') as t:
        root=Path(t);source=root/'source';(source/'game').mkdir(parents=True);(source/'docs').mkdir();shutil.copyfile(ROOT/'game/trace_art.rpy',source/'game/trace_art.rpy')
        (source/'docs/assets.csv').write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\n',encoding='utf8')
        story=root/'story.json';subprocess.run(['node',str(ROOT/'tools/test_dialogue_layers.cjs'),str(story)],check=True)
        out=root/'rehearsal';build(source,story,out);(out/'game/test_dialogue.rpy').write_text(TEST,encoding='utf8')
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        for params in [('lint','--error-code'),('test','dialogue_layers','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(out),*params],cwd=root,env=env,check=True,timeout=120)
        assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
    print('OK native dialogue: host, sentence colour, save/load, rollback and traces.')
if __name__=='__main__':main()
