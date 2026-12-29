"""Optional actual offline Chromium candidate selection/download/apply smoke test."""
import json
import os
from pathlib import Path
import shutil
import tempfile
import zipfile
from playwright.sync_api import sync_playwright
from test_asset_intake import fixture, command, png, wav

def main():
    with tempfile.TemporaryDirectory(prefix='iwt-intake-browser-') as t:
        base=Path(t);root=base/'repo';fixture(root)
        package=base/'candidate.zip'
        with zipfile.ZipFile(package,'w') as z:
            z.writestr('A09/背景.png',png(81));z.writestr('A09/聲音.wav',wav());z.writestr('readme.txt',b'not imported')
        review=base/'review'
        result=command(root,'inspect',package,'--batch','a09','--output',review)
        ext=[]
        errors=[]
        with sync_playwright() as p:
            exe=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or p.chromium.executable_path
            browser=p.chromium.launch(executable_path=exe,headless=True,args=['--no-sandbox','--allow-file-access-from-files'])
            page=browser.new_page(accept_downloads=True,viewport={'width':1280,'height':900})
            page.on('request',lambda req:ext.append(req.url) if req.url.startswith(('http://','https://')) else None)
            page.on('pageerror',lambda err:errors.append(str(err)))
            page.goto((review/'review.html').resolve().as_uri())
            assert page.get_by_text('IWT｜A 組交件候選審稿').count()==1
            page.wait_for_function("Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)")
            assert page.locator('audio').count()==1
            assert page.locator('#download').is_disabled()
            page.locator('#search').fill('背景')
            page.locator('#all').click()
            assert page.locator('#count').inner_text()=='已選 1 件'
            assert page.locator('#download').is_disabled()
            page.locator('#consent').check()
            with page.expect_download() as d:
                page.locator('#download').click()
            plan=base/'plan.json';d.value.save_as(plan)
            parsed=json.loads(plan.read_text(encoding='utf8'))
            background=next(x for x in result['files'] if x['source']=='A09/背景.png')
            assert parsed['selected']==[background['id']] and parsed['engine_approved'] is False
            page.locator('#filter').select_option('忽略')
            page.locator('#search').fill('')
            assert page.locator('#list article').count()==1
            page.set_viewport_size({'width':390,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1')
            assert not ext and not errors,(ext,errors)
            browser.close()
        imported=command(root,'apply','--review',review,'--plan',plan)
        assert [item['id'] for item in imported['files']]==[background['id']]
    print('OK Chromium offline: file image/audio references, selection/filter, explicit consent, JSON download, CLI apply, mobile overflow, no external requests.')

if __name__=='__main__':main()
