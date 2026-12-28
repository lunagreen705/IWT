"""Offline author-configured terminal preview with conditioned command and direct option."""
import json,os,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory(prefix='iwt-interaction-browser-') as temp:
        root=Path(temp);source=root/'story.json';subprocess.run(['node',str(ROOT/'tools/test_interaction.cjs'),'--fixture',str(source)],check=True)
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage'])
            page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':900});errors=[];req=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:req.append(r.url))
            page.goto((ROOT/'editor/story.html').as_uri());page.locator('#story-file').set_input_files(source)
            page.get_by_label('互動呈現').wait_for();assert page.get_by_label('互動呈現').input_value()=='terminal'
            page.get_by_label('互動面板標題').fill('Test terminal panel');page.get_by_label('互動面板標題').press('Tab')
            page.locator('#start').click();page.get_by_role('button',name='下一句').click();page.get_by_role('button',name='下一句').click()
            query=page.locator('#terminal-query');query.fill('skip');page.get_by_role('button',name='執行命令').click();assert '查無' in page.locator('#terminal-notice').inner_text();assert '"insight":0' in page.locator('#state').inner_text()
            query.fill('w17');query.press('Enter');assert 'Done.' in page.locator('#player').inner_text() and '"insight":2' in page.locator('#state').inner_text()
            page.locator('#back').click();assert query.is_visible();assert page.get_by_role('button',name='Wait one minute').is_visible()
            page.get_by_role('button',name='Wait one minute').click();assert 'Done.' in page.locator('#player').inner_text()
            with page.expect_download() as event:page.locator('#save-story').click()
            out=root/'updated.json';event.value.save_as(out);o=json.loads(out.read_text());assert o['interactions'][0]['title']=='Test terminal panel' and o['interactions'][0]['entries'][1]['aliases']==['SKIP']
            assert not errors,errors;assert all(x.startswith(('file:','data:','blob:')) for x in req),req
            browser.close()
    print('OK interaction author/browser: configure existing menu, unavailable command blocked, valid command, rollback and accessible direct choice.')
if __name__=='__main__':main()
