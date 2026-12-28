"""Seed the shared workspace, preview original approved base, retain author edits."""
import argparse,json,os,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,default=ROOT);a=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='iwt-approved-browser-') as tmp,sync_playwright() as w:
        root=Path(tmp);browser=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage']);page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':900});errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.on('dialog',lambda d:d.accept())
        page.goto((ROOT/'editor/workspace.html').as_uri());page.locator('#seed-profiles').click();assert '6 角色' in page.locator('#summary').inner_text()
        page.locator('#seed-profiles').click();assert '加入 0' in page.locator('#status').inner_text()
        page.locator('[data-tool=characters]').click();page.wait_for_function("!document.getElementById('collect').disabled")
        frame=page.frame_locator('#frame');assert frame.locator('#roster button').count()==6;assert frame.get_by_label('基礎立繪',exact=True).input_value()=='spr_nora_01'
        frame.locator('#root-file').set_input_files(a.source.resolve())
        frame.locator('#preview-info').filter(has_text='spr_nora_01').wait_for()
        frame.get_by_label('角色整體備註').fill('Technical author note to preserve.');frame.get_by_label('角色整體備註').press('Tab')
        page.locator('#collect').click();page.wait_for_function("document.getElementById('status').textContent.includes('已帶回 角色')")
        with page.expect_download() as event:page.locator('#save').click()
        saved=root/'workspace.json';event.value.save_as(saved);page.locator('#file').set_input_files(saved);page.locator('#seed-profiles').click();assert '保留 6' in page.locator('#status').inner_text()
        with page.expect_download() as event:page.locator('#save').click()
        result=root/'again.json';event.value.save_as(result);obj=json.loads(result.read_text());assert len(obj['profiles']['characters'])==6 and obj['profiles']['characters'][0]['notes']=='Technical author note to preserve.'
        assert not errors,errors;assert all(x.startswith(('file:','data:','blob:')) for x in requests),requests
        browser.close()
    print('OK approved starter browser: six base references, real source preview, no duplicate and author note preserved.')
if __name__=='__main__':main()
