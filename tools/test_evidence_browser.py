"""Private local catalogue, evidence image preview and unchanged route in Chromium."""
import json,os,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from test_directed_rehearsal import png
ROOT=Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory(prefix='iwt-evidence-browser-') as tmp:
        root=Path(tmp);source=root/'story.json';subprocess.run(['node',str(ROOT/'tools/test_evidence.cjs'),'--fixture',str(source)],check=True)
        repo=root/'repo';(repo/'docs').mkdir(parents=True);png(repo/'game/art/old.png',True);png(repo/'art/new.png',True)
        (repo/'docs/assets.csv').write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\nsheet_old,道具,已完成,引擎,game/art/old.png,10x12,測試,fixture\nsheet_new,道具,已完成,待接入,art/new.png,10x12,測試,fixture\n',encoding='utf8')
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage'])
            page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':900});errs=[];requests=[];page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:requests.append(r.url))
            page.goto((ROOT/'editor/story.html').as_uri());page.locator('#story-file').set_input_files(source);page.locator('#evidence-root').set_input_files(repo)
            page.wait_for_function("document.getElementById('evidence-status').textContent.includes('2 項')")
            assert page.get_by_label('證物 1 ID').input_value()=='sheet_old';assert '尚未核准' in page.locator('#checks').inner_text()
            page.locator('#start').click();page.get_by_role('button',name='下一句').click();page.get_by_role('button',name='下一句').click();before=page.locator('#state').inner_text()
            page.locator('#player details summary').click();page.wait_for_function("Array.from(document.querySelectorAll('#player img')).every(x=>x.complete&&x.naturalWidth===10)&&document.querySelectorAll('#player img').length===2")
            assert '僅候選／參考預覽' in page.locator('#player details').inner_text()
            assert page.locator('#state').inner_text()==before
            page.get_by_role('button',name='Wait one minute').click();assert 'Done.' in page.locator('#player').inner_text() and '"insight":2' in page.locator('#state').inner_text()
            assert not errs,errs;assert all(x.startswith(('file:','data:','blob:')) for x in requests),requests
            browser.close()
    print('OK evidence browser: actual local catalogue/images, candidate labeling, no state change from inspection, original branch.')
if __name__=='__main__':main()
