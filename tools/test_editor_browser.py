"""Optional browser smoke test; requires Python Playwright and Chromium.
No network calls are allowed. Run from repo root: python tools/test_editor_browser.py
"""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as p, TemporaryDirectory() as temp:
    browser_path = os.environ.get('CHROMIUM_PATH')
    browser = p.chromium.launch(**({'executable_path': browser_path} if browser_path else {}), args=['--no-sandbox'])
    ctx = browser.new_context(accept_downloads=True, viewport={'width':1360,'height':900}, offline=True)
    page = ctx.new_page()
    errors = []
    requests = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda req: requests.append(req.url))
    page.on('dialog', lambda d:d.accept())
    page.goto((root/'editor/index.html').as_uri())
    assert page.locator('#export').is_disabled()
    page.get_by_label('第 1 句內容').fill('測試開場')
    page.locator('#add-scene').click()
    page.locator('#id').fill('stay')
    page.locator('#id').press('Tab')
    page.get_by_label('第 1 句角色').select_option('vera')
    page.get_by_label('第 1 句內容').fill('測試回應')
    page.locator('#scenes button').first.click()
    page.locator('#add-choice').click()
    page.get_by_label('第 1 個選項文字').fill('留下')
    page.get_by_label('第 1 個選項去向').select_option('stay')
    assert not page.locator('#export').is_disabled()
    page.locator('#restart').click()
    assert page.locator('#text').inner_text()=='測試開場'
    page.get_by_role('button',name='下一句').click()
    page.locator('#preview-actions').get_by_role('button',name='留下').click()
    assert page.locator('#speaker').inner_text()=='維拉'
    assert page.locator('#text').inner_text()=='測試回應'
    with page.expect_download() as saved:
        page.locator('#save').click()
    path=Path(temp)/'draft.json'
    saved.value.save_as(path)
    draft=json.loads(path.read_text())
    assert draft['scenes'][0]['choices'][0]['target']=='stay'
    with page.expect_download() as exported:
        page.locator('#export').click()
    out=Path(temp)/'draft.rpy'
    exported.value.save_as(out)
    assert 'jump iwt_ed_scene_stay' in out.read_text()
    page.locator('#new').click()
    page.locator('#file').set_input_files(str(path))
    page.wait_for_function("document.querySelector('#lines textarea').value === '測試開場'")
    page.locator('#scenes button').last.click()
    page.locator('#id').fill('end_scene')
    page.locator('#id').press('Tab')
    page.locator('#scenes button').first.click()
    assert page.get_by_label('第 1 個選項去向').input_value()=='end_scene'
    page.locator('#scenes button').last.click()
    page.locator('#delete-scene').click()
    assert page.locator('#export').is_disabled()
    assert '不存在' in page.locator('#validation').inner_text()
    assert not errors, errors
    assert not [url for url in requests if url.startswith(('http:', 'https:'))], requests
    browser.close()
print('OK IWT Editor offline Chromium: edit, rename, branch, preview, JSON/RPY download, reopen, broken target protection.')
