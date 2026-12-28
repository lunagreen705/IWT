"""Actual original card, generated geometry, selected temporary traces and show/hide."""
import argparse,hashlib,os,shutil,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--card',type=Path,default=ROOT/'game/art/ink/clear-window.png');a=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='iwt-glass-browser-') as tmp:
        root=Path(tmp);direction=root/'direction.json';subprocess.run(['node',str(ROOT/'tools/test_glass.cjs'),'--fixture',str(direction)],check=True)
        repo=root/'repo';(repo/'docs').mkdir(parents=True);dest=repo/'game/art/ink/clear-window.png';dest.parent.mkdir(parents=True);shutil.copyfile(a.card,dest)
        (repo/'docs/assets.csv').write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\nwindow_card,扉頁,已完成,引擎,game/art/ink/clear-window.png,400x460,測試,verified original\n',encoding='utf8')
        with sync_playwright() as w:
            browser=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage'])
            page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':900});errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
            page.goto((ROOT/'editor/timeline.html').as_uri());page.locator('#root-file').set_input_files(repo);page.locator('#project-file').set_input_files(direction)
            page.wait_for_function("document.getElementById('status').textContent.includes('1 筆')")
            score="""() => {const d=document.getElementById('canvas').getContext('2d').getImageData(850,50,300,345).data;let sum=0;for(let i=0;i<d.length;i+=4)sum+=Math.max(0,d[i+1]-d[i]-15);return sum}"""
            page.wait_for_function("() => new Set(document.getElementById('canvas').getContext('2d').getImageData(850,50,300,345).data).size>10")
            initial=page.evaluate(score)
            page.locator('[data-glass-trace=vera]').check();page.wait_for_function(f"({score})()>{initial+1000}")
            green=page.evaluate(score);assert green>initial+1000
            page.locator('#next-page').click();page.wait_for_function(f"({score})()>{initial+1000}")
            page.locator('#next-page').click();page.wait_for_function(f"({score})()<{green-1000}")
            assert not errors,errors;assert all(x.startswith(('file:','data:','blob:')) for x in requests),requests
            browser.close()
    b=a.card.read_bytes();print('OK glass browser: original card',hashlib.sha1(('blob %d\0'%len(b)).encode()+b).hexdigest(),'real tinted pixels, prior show state and hide.')
if __name__=='__main__':main()
