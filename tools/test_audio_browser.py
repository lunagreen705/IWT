"""Offline Chromium: test volume ramp, re-use identical loop, crossfade and stop. Silent WAV fixtures only."""
import json,os,wave
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with TemporaryDirectory() as temp,sync_playwright() as p:
    d=Path(temp);repo=d/'IWT';(repo/'docs').mkdir(parents=True);(repo/'audio').mkdir()
    for name in ['a','b']:
        with wave.open(str(repo/f'audio/{name}.wav'),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(8000);f.writeframes(b'\0'*16000)
    (repo/'docs/assets.csv').write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\namb_a,環境音,已完成,引擎,audio/a.wav,PCM,test,silence\namb_b,環境音,已完成,引擎,audio/b.wav,PCM,test,silence\n')
    l={'speaker':'narrator','text':'Test audio'};s={'schema':1,'title':'Audio test','entry':'start','scenes':[{'id':'start','title':'Test','lines':[l],'choices':[],'next':''}]};cues=[]
    def cue(id,at,action,asset,volume,loop=False,**kwargs):cues.append({'id':id,'scene':'start','line':0,'anchor':l,'at':at,'type':'audio','data':{'channel':'ambience','action':action,'asset':asset,'volume':volume,'loop':loop,**kwargs}})
    cue('loop',0,'play','amb_a',.25,True,fadeIn=60);cue('volume',160,'volume','',.7,ramp=80);cue('same',400,'play','amb_a',.6,True,fadeIn=50);cue('cross',700,'play','amb_b',.4,True,fadeIn=100,fadeOut=100);cue('stop',1000,'stop','',0,fadeOut=120)
    project=d/'direction.json';project.write_text(json.dumps({'kind':'iwt-direction','schema':1,'script':s,'compositions':[],'cues':cues}))
    chrome=os.environ.get('CHROMIUM_PATH');b=p.chromium.launch(**({'executable_path':chrome} if chrome else {}),args=['--no-sandbox']);ctx=b.new_context(offline=True,viewport={'width':1400,'height':900});ctx.add_init_script("window.__tracks=[];const NativeAudio=window.Audio;window.Audio=function(...args){const a=new NativeAudio(...args);window.__tracks.push(a);return a;};");page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto((root/'editor/timeline.html').as_uri());page.locator('#root-file').set_input_files(str(repo));page.wait_for_function("document.querySelector('#status').textContent.includes('2 筆')");page.locator('#project-file').set_input_files(str(project));page.wait_for_function("document.querySelector('#script-title').textContent==='Audio test'");page.locator('#play').click();page.wait_for_function("window.__tracks.length===1 && window.__tracks[0].volume>.65");page.wait_for_function("window.__tracks.length===2");page.wait_for_function("document.querySelector('#play-events').textContent.includes('本頁演出完成')");page.wait_for_timeout(220);tracks=page.evaluate("window.__tracks.map(a=>({volume:a.volume,paused:a.paused,asset:a.iwtAsset}))");assert len(tracks)==2,tracks;assert all(a['paused'] and abs(a['volume'])<.01 for a in tracks),tracks;assert not errors,errors;b.close()
print('OK audio browser: volume ramp, identical loop reused, outgoing fade, next loop fade-in, stop/dispose.')
