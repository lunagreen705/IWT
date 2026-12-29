"""Real offline browser: auto-collect, local recovery history, restore, export, no network."""
import json,os,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory(prefix='iwt-recover-') as tmp:
        root=Path(tmp);fixture=root/'story.json'
        subprocess.run(['node',str(ROOT/'tools/test_workspace.cjs'),'--fixture',str(fixture)],check=True)
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage'])
            page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':900})
            errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.on('dialog',lambda d:d.accept())
            url=(ROOT/'editor/workspace.html').as_uri()
            page.goto(url);page.wait_for_function("document.getElementById('recovery-status').textContent.includes('已啟用')")
            page.locator('#logic-file').set_input_files(fixture)
            page.wait_for_function("document.getElementById('status').textContent.includes('已載入獨立')")
            frame=page.frame_locator('#frame')
            def tool(name):
                page.locator('[data-tool='+name+']').click();page.wait_for_function("!document.getElementById('collect').disabled")
            tool('script')
            frame.locator('#scene-title').fill('Recover first title')
            # Switch immediately, without pressing the manual collect button.
            tool('timeline');assert 'Recover first title' in frame.locator('body').inner_text()
            page.wait_for_function("document.getElementById('recovery-list').options.length>1")
            first=page.locator('#recovery-list').input_value()
            tool('script');frame.locator('#scene-title').fill('Recover latest title')
            page.wait_for_function("document.getElementById('recovery-list').options.length>2")
            page.reload();page.wait_for_function("document.getElementById('recovery-status').textContent.includes('已啟用')")
            page.locator('#recover').click();page.wait_for_function("document.getElementById('status').textContent.includes('已載入獨立')")
            tool('script');assert frame.locator('#scene-title').input_value()=='Recover latest title'
            # Restore an older explicit revision, while keeping latest history.
            page.locator('#recovery-list').select_option(first);page.locator('#recover').click()
            page.wait_for_function("document.getElementById('frame').hidden")
            tool('script');assert frame.locator('#scene-title').input_value()=='Recover first title'
            # Export must flush the active iframe even before debounce.
            frame.locator('#scene-title').fill('Final immediate export')
            with page.expect_download() as event:page.locator('#save').click()
            path=root/'saved.json';event.value.save_as(path)
            assert json.loads(path.read_text())['logic']['direction']['script']['scenes'][0]['title']=='Final immediate export'
            assert all(x.startswith(('file:','data:','blob:')) for x in requests),requests
            assert not errors,errors
            # A disabled local database must not falsely report a save or disable exports.
            missing=browser.new_page(accept_downloads=True)
            missing.add_init_script("Object.defineProperty(window, 'indexedDB', {value:undefined});Object.defineProperty(window, 'localStorage', {value:undefined})")
            missing.goto(url);missing.wait_for_function("document.getElementById('recovery-status').textContent.includes('不可用')")
            missing.locator('#title').fill('Manual fallback')
            with missing.expect_download() as fallback:missing.locator('#save').click()
            path=root/'fallback.json';fallback.value.save_as(path);assert json.loads(path.read_text())['title']=='Manual fallback'
            browser.close()
    print('OK workspace recovery: uncollected switch/export, offline snapshots, reload, explicit old revision, no-storage export fallback.')
if __name__=='__main__':main()
