"""Actual browser midpoint pixels with synthetic technical red/blue stages and an opaque mask."""
import json,os,struct,tempfile,zlib
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_mask_engine import make_mask
ROOT=Path(__file__).resolve().parents[1]
def solid(path,rgb):
    path.parent.mkdir(parents=True,exist_ok=True)
    def chunk(name,data):return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
    raw=(b'\0'+bytes(rgb)*1280)*720;path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1280,720,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
def main():
    with tempfile.TemporaryDirectory(prefix='iwt-mask-browser-') as tmp:
        root=Path(tmp);repo=root/'repo';(repo/'docs').mkdir(parents=True);solid(repo/'game/art/red.png',(230,15,15));solid(repo/'game/art/blue.png',(15,15,230));make_mask(repo/'game/art/mask.png')
        (repo/'docs/assets.csv').write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\nred,背景,已完成,引擎,game/art/red.png,1280x720,測試,fixture\nblue,背景,已完成,引擎,game/art/blue.png,1280x720,測試,fixture\nmask,動效,已完成,引擎,game/art/mask.png,1280x720,測試,fixture\n',encoding='utf8')
        lines=[{'speaker':'narrator','text':'Red technical stage.'},{'speaker':'narrator','text':'Blue technical stage.'}]
        script={'schema':1,'title':'Test mask','entry':'start','scenes':[{'id':'start','title':'Test','lines':lines,'choices':[],'next':''}]}
        comps=[{'id':id,'layout':{'schema':1,'title':id,'background':id,'dialogueGuide':True,'slots':[]}} for id in ('red','blue')]
        cues=[{'id':'comp_'+id,'scene':'start','line':i,'anchor':lines[i],'at':0,'type':'composition','data':{'composition':id,'opacity':1}} for i,id in enumerate(('red','blue'))]+[{'id':'test_mask','scene':'start','line':1,'anchor':lines[1],'at':0,'type':'transition','data':{'mode':'mask','duration':1400,'maskAsset':'mask','ramp':8,'reverse':False}}]
        direction=root/'direction.json';direction.write_text(json.dumps({'kind':'iwt-direction','schema':1,'script':script,'compositions':comps,'cues':cues}))
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage'])
            page=browser.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto((ROOT/'editor/timeline.html').as_uri());page.locator('#root-file').set_input_files(repo);page.locator('#project-file').set_input_files(direction)
            page.wait_for_function("document.getElementById('status').textContent.includes('3 筆')");page.locator('#next-page').click()
            sample="const c=document.getElementById('canvas').getContext('2d'),l=c.getImageData(100,100,1,1).data,r=c.getImageData(1100,100,1,1).data;"
            page.locator('#play').click();page.wait_for_function("()=>{"+sample+"return l[2]>200&&r[0]>200}")
            page.wait_for_function("()=>{"+sample+"return l[2]>200&&r[2]>200}")
            page.get_by_label('反向（黑先）').check();page.locator('#play').click();page.wait_for_function("()=>{"+sample+"return l[0]>200&&r[2]>200}")
            page.wait_for_function("()=>{"+sample+"return l[2]>200&&r[2]>200}")
            assert not errors,errors;browser.close()
    print('OK mask browser: actual midpoint white/black and reversed reveal pixel colors.')
if __name__=='__main__':main()
