"""Check actual preview blur pixels and authored JSON preservation in low-load mode."""
import json,os,struct,tempfile,zlib
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory(prefix='iwt-low-load-browser-') as tmp:
        root=Path(tmp);repo=root/'repo';(repo/'docs').mkdir(parents=True);(repo/'art').mkdir()
        def chunk(n,d):return struct.pack('>I',len(d))+n+d+struct.pack('>I',zlib.crc32(n+d)&0xffffffff)
        raw=(b'\0'+b'\0\0\0'*640+b'\xff\xff\xff'*640)*720
        (repo/'art/bg.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1280,720,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
        (repo/'docs/assets.csv').write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\nbg_test,背景,已完成,引擎,art/bg.png,1280x720,test,fixture\n',encoding='utf8')
        line={'speaker':'narrator','text':'Technical sharp edge.'};script={'schema':1,'title':'Low load test','entry':'start','scenes':[{'id':'start','title':'Test','lines':[line],'choices':[],'next':''}]}
        comp={'id':'comp','layout':{'schema':1,'title':'Test comp','background':'bg_test','dialogueGuide':True,'slots':[]}}
        d={'kind':'iwt-direction','schema':1,'script':script,'compositions':[comp],'cues':[{'id':'composition','scene':'start','line':0,'anchor':line,'at':0,'type':'composition','data':{'composition':'comp','opacity':1}},{'id':'blur','scene':'start','line':0,'anchor':line,'at':0,'type':'lighting','data':{'target':'scene','actor':'','color':'#ffffff','opacity':0,'blur':10}}]}
        project=root/'direction.json';project.write_text(json.dumps(d))
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage']);page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto((ROOT/'editor/timeline.html').as_uri());page.locator('#root-file').set_input_files(repo);page.locator('#project-file').set_input_files(project)
            pixel="document.getElementById('canvas').getContext('2d').getImageData(638,200,1,1).data[0]";page.wait_for_function(f'{pixel}>30 && {pixel}<200')
            page.locator('#performance').check();page.wait_for_function(f'{pixel}<5')
            page.locator('#performance').uncheck();page.wait_for_function(f'{pixel}>30 && {pixel}<200')
            with page.expect_download() as event:page.locator('#save-project').click()
            saved=root/'saved.json';event.value.save_as(saved);assert json.loads(saved.read_text())==d
            assert not errors,errors;browser.close()
    print('OK low-load browser: blurred edge becomes sharp, restores original blur, exported cue state unchanged.')
if __name__=='__main__':main()
