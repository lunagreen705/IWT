"""Native DOS/record/schedule adapters reuse author-owned Ren'Py choices and effects."""
import argparse,json,os,subprocess,tempfile
from pathlib import Path
from build_rehearsal import ROOT,build
from test_directed_rehearsal import fixture
TEST='''testcase directed_interaction:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert screen "iwt_directed_say" timeout 4.0
    click id "ed_next"
    click id "ed_next"
    assert screen "choice" timeout 4.0
    assert eval (iwt_directed_command_action(renpy.get_screen("choice").scope["items"],renpy.get_screen("choice").scope["iwt_interaction"],"skip") is None)
    type "skip" id "ed_terminal_input"
    click id "ed_terminal_execute"
    assert screen "choice"
    assert eval (iwt_logic_flags["insight"] == 0 and iwt_logic_traces == ("vera",))
    click id "ed_terminal_alternatives"
    assert text "Wait one minute"
    assert not text "Skip"
    keysym "K_BACKSPACE" id "ed_terminal_input"
    keysym "K_BACKSPACE" id "ed_terminal_input"
    keysym "K_BACKSPACE" id "ed_terminal_input"
    keysym "K_BACKSPACE" id "ed_terminal_input"
    type "w17" id "ed_terminal_input"
    click id "ed_terminal_execute"
    assert eval (iwt_directed_page == ("end",0) and iwt_logic_flags["insight"] == 2 and iwt_logic_traces == ("vera","mila")) timeout 4.0
    keysym "rollback"
    assert screen "choice" timeout 4.0
    assert eval (iwt_logic_flags["insight"] == 0 and iwt_logic_traces == ("vera",))
    click id "ed_terminal_alternatives"
    click "Wait one minute"
    assert eval (iwt_directed_page == ("end",0) and iwt_logic_flags["insight"] == 2) timeout 4.0
    click id "ed_next"
    assert text "Inspect technical record." timeout 4.0
    click "Inspect technical record."
    assert eval (iwt_directed_page == ("schedule",0)) timeout 4.0
    click id "ed_next"
    assert text "Choose technical time." timeout 4.0
    click "Choose technical time."
    assert eval (iwt_directed_page == ("final",0)) timeout 4.0
    click id "ed_next"
'''
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sdk',type=Path);a=p.parse_args();exe=a.sdk.resolve()/('renpy.exe' if os.name=='nt' else 'renpy.sh')
    with tempfile.TemporaryDirectory(prefix='iwt-native-interaction-') as tmp:
        root=Path(tmp);source=root/'source';story=root/'story.json';fixture(source,story)
        code="""const fs=require('node:fs'),L=require(process.argv[1]);const p=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));L.scene(p,'end').choices.push({text:'Inspect technical record.',target:'schedule'});L.script(p).scenes.push({id:'schedule',title:'Technical schedule',lines:[{speaker:'narrator',text:'Technical schedule.'}],choices:[{text:'Choose technical time.',target:'final'}],next:''},{id:'final',title:'Technical end',lines:[{speaker:'narrator',text:'Finished technical test.'}],choices:[],next:''});const t=L.newInteraction(p,'start','terminal');t.title='Test terminal';t.prompt='Enter an archive code';t.entries[0].aliases=['W17'];t.entries[1].aliases=['SKIP'];p.interactions=[t,L.newInteraction(p,'end','investigation'),L.newInteraction(p,'schedule','schedule')];fs.writeFileSync(process.argv[2],JSON.stringify(p));"""
        subprocess.run(['node','-e',code,str(ROOT/'editor/story-core.js'),str(story)],check=True)
        out=root/'rehearsal';build(source,story,out);(out/'game/test_interaction.rpy').write_text(TEST,encoding='utf8')
        env=dict(os.environ,RENPY_PATH_TO_SAVES=str(root/'saves'))
        if os.name!='nt' and not(env.get('DISPLAY') or env.get('WAYLAND_DISPLAY')):env.setdefault('SDL_VIDEO_DRIVER','offscreen');env.setdefault('SDL_AUDIO_DRIVER','dummy')
        for params in [('lint','--error-code'),('test','directed_interaction','--nopersist','--report-detailed')]:subprocess.run([str(exe),str(out),*params],cwd=root,env=env,check=True,timeout=120)
        assert '[rpytest] Status: PASSED' in (out/'log.txt').read_text(encoding='utf8',errors='replace')
    print('OK native three presentation adapters: typed visible command, invalid command no state mutation, alternate text choice, unchanged effects and routes.')
if __name__=='__main__':main()
