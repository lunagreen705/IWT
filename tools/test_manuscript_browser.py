"""Actual offline manuscript preview, adopt and file round trip."""
import json,os,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory(prefix='iwt-manuscript-browser-') as temp:
        root=Path(temp)
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage'])
            page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':900});errors=[];req=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:req.append(r.url));page.on('dialog',lambda d:d.accept())
            page.goto((ROOT/'editor/index.html').as_uri());page.locator('#manuscript-open').click()
            page.locator('#manuscript-text').fill('First paragraph.\nSecond line.\n\n@literal [sample] {test}')
            page.locator('#manuscript-title').fill('Test imported manuscript');page.locator('#manuscript-preview').click();assert '2 頁' in page.locator('#manuscript-result').inner_text()
            page.locator('#manuscript-adopt').click();assert page.locator('#title').input_value()=='Test imported manuscript'
            with page.expect_download() as event:page.locator('#manuscript-export').click()
            text=root/'manuscript.txt';event.value.save_as(text);assert '@@literal [sample] {test}' in text.read_text()
            page.locator('#manuscript-open').click();page.locator('#manuscript-file').set_input_files(text);page.wait_for_function("document.getElementById('manuscript-mode').value==='structured'")
            page.locator('#manuscript-preview').click();assert '2 頁' in page.locator('#manuscript-result').inner_text()
            page.locator('#manuscript-text').fill('@iwt-manuscript 1\n@title "bad"\n@entry start');page.locator('#manuscript-preview').click();assert page.locator('#manuscript-adopt').is_disabled()
            page.locator('#manuscript-cancel').click()
            with page.expect_download() as event:page.locator('#save').click()
            result=root/'draft.json';event.value.save_as(result);s=json.loads(result.read_text());assert s['scenes'][0]['lines'][1]['text']=='@literal [sample] {test}'
            assert not errors,errors;assert all(x.startswith(('file:','data:','blob:')) for x in req),req
            browser.close()
    print('OK manuscript browser: paste, preview, adopt, structured download, reload, invalid draft rejected, JSON unchanged.')
if __name__=='__main__':main()
