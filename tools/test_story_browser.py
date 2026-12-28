"""Optional, offline Chromium/Playwright B21 editor smoke test."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
with TemporaryDirectory() as temp,sync_playwright() as p:
    directory=Path(temp);fixture=directory/'logic.json';subprocess.run(['node',str(root/'tools/test_story_editor.cjs'),'--fixture',str(directory/'fixture.rpy'),str(fixture)],check=True)
    chrome=os.environ.get('CHROMIUM_PATH');b=p.chromium.launch(**({'executable_path':chrome} if chrome else {}),args=['--no-sandbox']);ctx=b.new_context(offline=True,viewport={'width':1400,'height':900},accept_downloads=True);page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.on('dialog',lambda d:d.accept());page.goto((root/'editor/story.html').as_uri());page.locator('#story-file').set_input_files(str(fixture));page.wait_for_function("document.querySelectorAll('#flags .card').length===2");page.locator('#scan').click();assert '2 個可達狀態' in page.locator('#result').inner_text();assert 'unused' in page.locator('#result').inner_text()
    page.locator('#start').click();assert 'Read first.' in page.locator('#player').inner_text();assert '"met":true' in page.locator('#state').inner_text();page.locator('#player').get_by_role('button',name='下一句').click();page.locator('#player').get_by_role('button',name='下一句').click();assert page.locator('#player').get_by_role('button',name='Wait one minute').count()==1;assert page.locator('#player').get_by_role('button',name='Skip').count()==0;page.locator('#player').get_by_role('button',name='Wait one minute').click();assert '"insight":2' in page.locator('#state').inner_text();assert '維拉 → 米拉' in page.locator('#state').inner_text();page.locator('#back').click();assert '"insight":0' in page.locator('#state').inner_text();assert page.locator('#player').get_by_role('button',name='Wait one minute').count()==1
    # Rename a flag; conditions/effects must follow the same ID.
    page.get_by_label('旗標 ID',exact=True).first.fill('met_nora');page.get_by_label('旗標 ID',exact=True).first.press('Tab');page.locator('#scan').click();assert '2 個可達狀態' in page.locator('#result').inner_text()
    with page.expect_download() as d:page.locator('#save-story').click()
    f=directory/'saved.json';d.value.save_as(f);saved=json.loads(f.read_text());assert saved['flags'][0]['id']=='met_nora';assert saved['lineRules'][0]['effects'][0]['flag']=='met_nora';assert saved['choiceRules'][0]['when'][0]['flag']=='met_nora'
    with page.expect_download() as d:page.locator('#export-rpy').click()
    out=directory/'out.rpy';d.value.save_as(out);assert 'iwt_logic_flags["met_nora"]' in out.read_text();assert 'label iwt_logic_entry:' in out.read_text()
    # Remove flag (non-destructive to source; dependent rules become explicit errors).
    page.locator('#flags').get_by_role('button',name='移除旗標').first.click();page.locator('#scan').click();assert '旗標不存在' in page.locator('#result').inner_text();assert not errors,errors;assert not [q for q in requests if q.startswith(('http:','https:'))],requests;b.close()
print('OK B21 browser: flag/rule editing, conditioned choices, tone + trace, rollback, full-state scan, JSON/RPY export, missing reference warning, offline.')
