"""Offline UI for author-declared continuity, witness path, and saving changes."""
import json,os,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t,sync_playwright() as p:
    folder=Path(t);f=folder/'story.json';subprocess.run(['node',str(root/'tools/test_continuity.cjs'),str(f)],check=True)
    chrome=os.environ.get('CHROMIUM_PATH');b=p.chromium.launch(**({'executable_path':chrome} if chrome else {}),args=['--no-sandbox']);page=b.new_context(offline=True,accept_downloads=True).new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
    page.goto((root/'editor/story.html').as_uri());page.locator('#story-file').set_input_files(str(f));page.wait_for_selector('[data-rule=before_reveal]')
    page.locator('#scan').click();assert 'before_reveal｜未通過 1 / 2' in page.locator('#result').inner_text();assert '選項 2' in page.locator('#result').inner_text();assert 'conditional｜尚未觸發' in page.locator('#result').inner_text()
    page.locator('[data-rule=before_reveal]').get_by_label('檢核嚴重度').select_option('warning');page.locator('#scene').select_option('end');page.locator('#add-continuity').click();card=page.locator('[data-rule=check_1]');card.wait_for();card.get_by_label('檢核名稱').fill('New author rule');card.get_by_label('檢核名稱').press('Tab')
    card.locator('.continuity-require').get_by_role('button',name='＋ 條件').click();card.locator('.continuity-require').get_by_label('條件 1 種類').select_option('flag');card.locator('.continuity-require').get_by_label('條件 1 旗標').select_option('known')
    page.locator('#scan').click();assert 'check_1｜未通過 1 / 2' in page.locator('#result').inner_text()
    with page.expect_download() as download:page.locator('#save-story').click()
    out=folder/'saved.json';download.value.save_as(out);saved=json.loads(out.read_text());assert saved['continuityRules'][0]['severity']=='warning' and saved['continuityRules'][-1]['scene']=='end' and saved['continuityRules'][-1]['title']=='New author rule'
    assert not errors,errors;b.close()
print('OK browser continuity: author edits, route witnesses, severity, conditions and independent JSON save.')
