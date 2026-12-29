"""Offline browser verifies scene host, speaker code and page-local tint."""
import json,os,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t,sync_playwright() as p:
    folder=Path(t);story=folder/'logic.json';subprocess.run(['node',str(root/'tools/test_dialogue_layers.cjs'),str(story)],check=True)
    data=json.loads(story.read_text())['direction'];f=folder/'direction.json';f.write_text(json.dumps(data),encoding='utf8')
    chrome=os.environ.get('CHROMIUM_PATH');b=p.chromium.launch(**({'executable_path':chrome} if chrome else {}),args=['--no-sandbox']);page=b.new_context(offline=True,accept_downloads=True).new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((root/'editor/timeline.html').as_uri());page.locator('#project-file').set_input_files(str(f))
    def check(host,code,color):
        page.wait_for_function('(x)=>document.querySelector("#dialogue-overlay").dataset.host===x[0] && document.querySelector("#speaker-code").textContent===x[1] && document.querySelector("#subtitle").style.color===x[2]',arg=[host,code,color])
    check('vera','V.STEIN','rgb(255, 180, 111)')
    page.locator('#next-page').click();check('vera','M.STEIN','rgb(255, 255, 255)')
    page.locator('#next-page').click();check('aurelia','E.WEISS','rgb(195, 135, 255)')
    page.locator('#scene').select_option('second');check('nora','','rgb(255, 255, 255)')
    with page.expect_download() as saved:page.locator('#save-project').click()
    out=folder/'export.json';saved.value.save_as(out);assert json.loads(out.read_text())==data
    assert not errors,errors;b.close()
print('OK browser dialogue layer preview: host, speaker, sentence colour and scene reset.')
