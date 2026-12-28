"""Offline author preview: manual flags/traces select cue, actual story preview uses real state."""
import os,subprocess,tempfile,wave
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory(prefix='iwt-cue-browser-') as temp:
        root=Path(temp);story=root/'story.json';subprocess.run(['node',str(ROOT/'tools/test_cue_conditions.cjs'),'--fixture',str(story)],check=True)
        repo=root/'repo';(repo/'docs').mkdir(parents=True);(repo/'audio').mkdir()
        with wave.open(str(repo/'audio/silence.wav'),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(8000);f.writeframes(b'\0'*16000)
        (repo/'docs/assets.csv').write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\namb_test,環境音,已完成,引擎,audio/silence.wav,PCM,test,technical silence\n',encoding='utf8')
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage']);context=browser.new_context(offline=True,viewport={'width':1440,'height':900});context.add_init_script("window.__tracks=[];const NativeAudio=window.Audio;window.Audio=function(...a){const x=new NativeAudio(...a);window.__tracks.push(x);return x}")
            page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto((ROOT/'editor/timeline.html').as_uri());page.locator('#root-file').set_input_files(repo);page.locator('#logic-condition-file').set_input_files(story)
            page.wait_for_function("document.getElementById('status').textContent.includes('1 筆')");page.get_by_label('試看旗標 met').wait_for()
            page.locator('#play').click();page.wait_for_function("document.getElementById('play-events').textContent.includes('試看略過')");assert page.evaluate("window.__tracks.length")==0
            page.get_by_label('試看旗標 met').check();page.locator('[data-glass-trace=vera]').check();page.locator('#play').click();page.wait_for_function("window.__tracks.length===1 && window.__tracks[0].volume===.5")
            page.locator('#stop').click();page.goto((ROOT/'editor/story.html').as_uri());page.locator('#story-file').set_input_files(story);page.locator('#cue-conditions').wait_for();assert 'condition_audio' in page.locator('#cue-conditions').inner_text()
            page.locator('#start').click();assert '✓ 執行 condition_audio' in page.locator('#player').inner_text()
            assert not errors,errors;browser.close()
    print('OK conditional cue browser: unfulfilled condition silent, selected preview state plays loop, actual story flag/trace preview matches.')
if __name__=='__main__':main()
