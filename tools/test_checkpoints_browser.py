"""Browser records a real preview route and checks it against a revision offline."""
import json,os,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t,sync_playwright() as p:
    folder=Path(t);subprocess.run(['node',str(root/'tools/test_checkpoints.cjs'),str(folder)],check=True)
    chrome=os.environ.get('CHROMIUM_PATH');b=p.chromium.launch(**({'executable_path':chrome} if chrome else {}),args=['--no-sandbox']);page=b.new_context(offline=True,accept_downloads=True).new_page();errors=[];prompts=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:(prompts.append(d.message),d.accept()))
    page.goto((root/'editor/story.html').as_uri());page.locator('#story-file').set_input_files(str(folder/'start.json'));page.wait_for_function("document.querySelector('#scene').options.length===2")
    page.locator('#start').click();page.locator('#player').get_by_role('button',name='下一句').click();page.locator('#player').get_by_role('button',name='Follow').click();assert 'Target.' in page.locator('#player').inner_text()
    with page.expect_download() as download:page.locator('#checkpoint-save').click()
    saved=folder/'saved.json';download.value.save_as(saved);v=json.loads(saved.read_text());assert v['route'][0]['text']=='Follow' and v['state']['flags']['met'] is True and v['sceneKey'] and v['page']['id']
    page.locator('#story-file').set_input_files(str(folder/'revised.json'));page.wait_for_function("document.querySelector('#scene').value==='opening'")
    page.locator('#checkpoint-file').set_input_files(str(saved));page.wait_for_function("document.querySelector('#player').textContent.includes('Revised target.')")
    assert 'met' in page.locator('#state').inner_text() and '維拉' in page.locator('#state').inner_text();assert any('場次 ID 已改名' in x for x in prompts);assert not errors,errors;b.close()
print('OK browser preview checkpoint: record choice, reload revised draft, verify state and confirm relocated page.')
