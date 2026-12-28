"""Silent PCM only. Preview gain does not modify saved author cue targets."""
import json,os,wave,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory(prefix='iwt-mixer-browser-') as temp:
        root=Path(temp);repo=root/'repo';(repo/'docs').mkdir(parents=True);(repo/'audio').mkdir()
        categories={'music':'原創配樂','ambience':'環境音','sfx':'音效','detail':'音效'}
        header='id,類別,審核,使用,路徑,規格,場景或事件,備註\n';rows=[]
        for c,cat in categories.items():
            with wave.open(str(repo/f'audio/{c}.wav'),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(8000);f.writeframes(b'\0'*80000)
            rows.append(c+'_test,'+cat+',已完成,引擎,audio/'+c+'.wav,PCM,測試,純靜音技術檔')
        (repo/'docs/assets.csv').write_text(header+'\n'.join(rows)+'\n',encoding='utf8')
        line={'speaker':'narrator','text':'Technical silence only.'};script={'schema':1,'title':'Mixer technical test','entry':'start','scenes':[{'id':'start','title':'Test','lines':[line],'choices':[],'next':''}]}
        vols={'music':.8,'ambience':.6,'sfx':.5,'detail':.4}
        cues=[{'id':c+'_cue','scene':'start','line':0,'anchor':line,'at':0,'type':'audio','data':{'channel':c,'asset':c+'_test','action':'play','volume':v,'loop':c in ('music','ambience')}} for c,v in vols.items()]
        story=root/'direction.json';story.write_text(json.dumps({'kind':'iwt-direction','schema':1,'script':script,'compositions':[],'cues':cues}))
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage']);context=browser.new_context(offline=True,accept_downloads=True,viewport={'width':1440,'height':900})
            context.add_init_script("window.__tracks=[];const NativeAudio=window.Audio;window.Audio=function(...a){const x=new NativeAudio(...a);window.__tracks.push(x);return x}")
            page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto((ROOT/'editor/timeline.html').as_uri())
            page.locator('#root-file').set_input_files(repo);page.locator('#project-file').set_input_files(story);page.wait_for_function("document.getElementById('status').textContent.includes('4 筆')")
            page.locator('#play').click();page.wait_for_function("window.__tracks.length===4")
            def set_gain(key,value):page.locator(f'[data-preview-mix={key}]').evaluate("(el,value)=>{el.value=String(value);el.dispatchEvent(new Event('input',{bubbles:true}))}",value)
            set_gain('master',.5);set_gain('ambience',.2);set_gain('detail',.4)
            expected={'music':.4,'ambience':.06,'sfx':.25,'detail':.08}
            actual=page.evaluate("Object.fromEntries(window.__tracks.map(a=>[a.iwtChannel,[a.volume,a.iwtAuthoredVolume]]))")
            assert all(abs(actual[k][0]-v)<.001 and abs(actual[k][1]-vols[k])<.001 for k,v in expected.items()),actual
            set_gain('ambience',0);assert page.evaluate("window.__tracks.find(a=>a.iwtChannel==='ambience').volume")==0
            set_gain('ambience',1);assert abs(page.evaluate("window.__tracks.find(a=>a.iwtChannel==='ambience').volume")-.3)<.001
            with page.expect_download() as event:page.locator('#save-project').click()
            out=root/'saved.json';event.value.save_as(out);assert json.loads(out.read_text())['cues']==cues
            page.locator('#stop').click();assert not errors,errors;browser.close()
    print('OK preview mixer: four independent gains plus master, mute/recover without authored cue data change.')
if __name__=='__main__':main()
