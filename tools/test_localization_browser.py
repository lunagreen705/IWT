"""Offline translation table round trip and stale source rejection in Chromium."""
import json,os,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory(prefix='iwt-loc-browser-') as tmp:
        root=Path(tmp);source=root/'original.json';table=root/'table.json';translated=root/'translated.json'
        subprocess.run(['node',str(ROOT/'tools/test_localization.cjs'),'--fixture',str(source),str(table),str(translated)],check=True)
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage'])
            page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':900})
            requests=[]; errors=[];page.on('request',lambda r:requests.append(r.url));page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto((ROOT/'editor/localization.html').as_uri())
            page.locator('#source-file').set_input_files(source);page.locator('#create').click();page.locator('#query').fill('line:start:0')
            field=page.locator('textarea[data-key="line:start:0"]');field.fill('Browser [literal] {ink} test.')
            assert page.locator('#export').is_disabled()
            page.locator('#fallback').check()
            with page.expect_download() as event:page.locator('#export').click()
            output=root/'browser-story.json';event.value.save_as(output);result=json.loads(output.read_text())
            assert result['direction']['script']['scenes'][0]['lines'][0]['text']=='Browser [literal] {ink} test.'
            assert result['localization']['missing']>0 and result['direction']['script']['scenes'][0]['choices']==json.loads(source.read_text())['direction']['script']['scenes'][0]['choices']
            with page.expect_download() as event:page.locator('#save-table').click()
            draft=root/'browser-table.json';event.value.save_as(draft)
            page.locator('#table-file').set_input_files(draft);assert '核對通過' in page.locator('#status').inner_text()
            assert field.input_value()=='Browser [literal] {ink} test.'
            stale=json.loads(draft.read_text());stale['entries'][0]['source']+='changed';bad=root/'stale.json';bad.write_text(json.dumps(stale,ensure_ascii=False))
            page.locator('#table-file').set_input_files(bad);assert '必須重新翻譯' in page.locator('#status').inner_text()
            assert field.input_value()=='Browser [literal] {ink} test.'
            page.locator('#unfinished').check();assert field.count()==0
            assert not errors,errors
            assert all(x.startswith(('file:','blob:','data:')) for x in requests),requests
            browser.close()
    print('OK localization browser: offline edit, filter, explicit fallback, JSON download/import, stale draft rejected.')
if __name__=='__main__':main()
