"""B61: render every source-selected A05 frame in real offline Chromium; no mock art."""
import argparse
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source',type=Path,default=ROOT)
    args=ap.parse_args()
    folder=args.source.resolve()/'art/a05'
    cast_text=(folder/'cast.js').read_text(encoding='utf8')
    actors=json.loads(cast_text.split('=',1)[1].strip().removesuffix(';'))
    assert len(actors)==6 and sum(len(a['frames']) for a in actors)==94
    references={f[k] for a in actors for f in a['frames'] for k in ('file','patch','portrait') if f.get(k)}
    for rel in references:
        target=(folder/rel).resolve()
        assert target.is_relative_to(folder.resolve()) and target.is_file(),f'Missing approved real art: {rel}'
    with sync_playwright() as pw:
        exe=os.getenv('CHROMIUM_PATH')
        # file:// draws correctly in the default browser but canvas pixel readback is
        # tainted; this test-only isolated, offline process permits local file readback.
        # The actual A05 viewer and user browser settings are unchanged.
        browser=pw.chromium.launch(**({'executable_path':exe} if exe else {}),args=['--no-sandbox','--allow-file-access-from-files'])
        page=browser.new_page(offline=True,viewport={'width':1280,'height':900})
        failures=[];requests=[]
        page.on('pageerror',lambda err:failures.append(str(err)))
        page.on('requestfailed',lambda req:failures.append(req.url+' '+str(req.failure)))
        page.on('request',lambda req:requests.append(req.url))
        page.goto((folder/'index.html').as_uri())
        # Each event produces a generation token. Wait on the latest generation,
        # never just on a previously drawn canvas.
        def ready(actor=None,key=None,group=None,shot=None):
            page.wait_for_function("""() => {
              const d=document.getElementById('stage').dataset;
              return d.pending && (d.ready===d.pending || d.error===d.pending)
            }""",timeout=15000)
            result=page.locator('#stage').evaluate("""el=>({...el.dataset,pixels:(()=>{
              const a=el.getContext('2d').getImageData(0,0,1280,720).data;
              let count=0,left=0,right=0,colored=0,hash=2166136261;
              for(let i=0;i<a.length;i+=4){
               if(a[i+3]){count++;if(i/4%1280<640)left++;else right++;
                if(a[i]!==a[i+1]||a[i+1]!==a[i+2])colored++;
               }
               if(i%64===0)hash=Math.imul(hash^a[i]^a[i+1]^(a[i+2]<<8)^a[i+3],16777619);
              }return {count,left,right,colored,hash};
            })()})""")
            assert result.get('ready')==result.get('pending'),result
            assert result['pixels']['count']>200,result
            for name,value in [('actor',actor),('frame',key),('group',group),('shot',shot)]:
                if value is not None:assert result[name]==str(value),(name,value,result)
            return result['pixels']
        ready()
        total=0;renders=0
        for i,actor in enumerate(actors):
            page.locator('#actors button').nth(i).click();ready(actor['id'])
            for group in range(3):
                frames=[f for f in actor['frames'] if (f['key'].startswith(f'A0{group}') if group else not f['key'].startswith('A0'))]
                assert page.locator('#group option').nth(group).is_disabled()==(not frames)
                if not frames:continue
                page.locator('#group').select_option(index=group)
                ready(actor['id'],frames[0]['key'],group)
                assert page.locator('#items button').count()==len(frames)
                for j,f in enumerate(frames):
                    page.locator('#items button').nth(j).click()
                    hashes=[]
                    for shot in range(4):
                        page.locator('#shots button').nth(shot).click()
                        pixels=ready(actor['id'],f['key'],group,shot)
                        hashes.append(pixels['hash']);renders+=1
                    if not f.get('onlyHead'):assert len(set(hashes))>=2,(actor['id'],f['key'],'crop did not change')
                    else:assert pixels['colored']==0,(actor['id'],f['key'],'only-head must be grayscale')
                    assert f['title'] in page.locator('#status').inner_text()
                    total+=1
                # compare, grayscale, night shade verify actual canvas geometry
                page.locator('#compare').click()
                pixels=ready(actor['id'],frames[-1]['key'],group)
                assert min(pixels['left'],pixels['right'])>100
                page.locator('#gray').click()
                gray=ready(actor['id'],frames[-1]['key'],group)
                assert gray['colored']==0
                page.locator('#shade').click()
                night=ready(actor['id'],frames[-1]['key'],group)
                assert night['hash']!=gray['hash']
                page.locator('#shade').click();page.locator('#gray').click();page.locator('#compare').click()
                ready(actor['id'],frames[-1]['key'],group)
                page.locator('#next').click();ready(actor['id'],frames[0]['key'],group)
                page.keyboard.press('ArrowLeft');ready(actor['id'],frames[-1]['key'],group)
        assert total==94 and renders==376
        # One browser task issues rapid synchronous changes before decode settles.
        page.evaluate("""() => {for(let n=0;n<30;n++){document.querySelectorAll('#actors button')[n%6].click();document.querySelectorAll('#shots button')[n%4].click()}document.querySelector('#reset').click()}""")
        ready(actors[1]['id'],actors[1]['frames'][0]['key'],0,2)
        assert all(page.locator('#'+k).get_attribute('aria-pressed')=='false' for k in ('compare','gray','shade'))
        assert not failures,failures
        assert requests and all(x.startswith('file:') or x.startswith('data:') for x in requests),requests
        browser.close()
    print(f'PASS real offline A05: {total} frames, {renders} crops, 6 actors, {len(references)} local art references; compare/grayscale/night/reset/wrapping/rapid switches; no network or browser errors.')
if __name__=='__main__':main()
