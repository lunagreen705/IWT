"""Offline actual embedded-editor exchange and build export."""
import json,os,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory(prefix='iwt-workspace-browser-') as tmp:
        root=Path(tmp);source=root/'source.json';subprocess.run(['node',str(ROOT/'tools/test_workspace.cjs'),'--fixture',str(source)],check=True)
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage'])
            page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':900})
            errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.on('dialog',lambda d:d.accept())
            page.goto((ROOT/'editor/workspace.html').as_uri());page.locator('#logic-file').set_input_files(source)
            page.locator('[data-tool=script]').click();page.locator('#collect').wait_for();page.wait_for_function("!document.getElementById('collect').disabled")
            frame=page.frame_locator('#frame');frame.locator('#scene-title').fill('Workspace scene title');page.locator('#collect').click();page.wait_for_function("document.getElementById('status').textContent.includes('已帶回')")
            page.locator('[data-tool=timeline]').click();page.wait_for_function("!document.getElementById('collect').disabled");assert 'Workspace scene title' in frame.locator('body').inner_text()
            page.locator('#collect').click();page.wait_for_function("document.getElementById('status').textContent.includes('已帶回 時間軸')")
            page.locator('[data-tool=characters]').click();page.wait_for_function("!document.getElementById('collect').disabled");frame.locator('#cast').click();page.locator('#collect').click();page.wait_for_function("document.getElementById('summary').textContent.includes('6 角色')")
            page.locator('[data-tool=assets]').click();page.wait_for_function("!document.getElementById('collect').disabled");assert frame.locator('#profile-character option').count()==6
            frame.locator('#scene-title').fill('Workspace composition');page.locator('#collect').click();page.wait_for_function("document.getElementById('status').textContent.includes('已帶回 素材構圖')")
            page.locator('#attach-layout').click();page.wait_for_function("document.getElementById('summary').textContent.includes('1 構圖')")
            page.locator('[data-tool=story]').click();page.wait_for_function("!document.getElementById('collect').disabled");page.locator('#collect').click();page.wait_for_function("document.getElementById('status').textContent.includes('已帶回 條件留痕')")
            page.locator('[data-tool=graph]').click();page.wait_for_function("!document.getElementById('collect').disabled")
            page.locator('#collect').click();page.wait_for_function("document.getElementById('status').textContent.includes('已帶回 分支節點')")
            page.locator('[data-tool=localization]').click();page.wait_for_function("!document.getElementById('collect').disabled");frame.locator('#create').click();page.locator('#collect').click();page.wait_for_function("document.getElementById('summary').textContent.includes('1 譯表')")
            with page.expect_download() as event:page.locator('#save').click()
            saved=root/'workspace.json';event.value.save_as(saved);obj=json.loads(saved.read_text());assert obj['profiles']['characters'][0]['id']=='nora' and obj['logic']['direction']['compositions'][0]['layout']['title']=='Workspace composition'
            with page.expect_download() as event:page.locator('#build').click()
            out=root/'logic.json';event.value.save_as(out);new=json.loads(out.read_text());assert new['direction']['script']['scenes'][0]['title']=='Workspace scene title'
            assert not errors,errors;assert all(x.startswith(('file:','data:','blob:')) for x in requests),requests
            browser.close()
    print('OK workspace browser: seven tool frames, live canonical exchanges, complete workspace and build JSON without network.')
if __name__=='__main__':main()
