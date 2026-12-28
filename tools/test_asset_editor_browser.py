"""Optional Chromium/Playwright B19 offline visual smoke test using synthetic assets."""
import json
import struct
import zlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]

def png(path, w=12, h=18, opaque=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    def chunk(kind, data):
        return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
    rows=[]
    for y in range(h):
        row=bytearray([0])
        for x in range(w): row.extend([90,160,90,255 if opaque or (2<=x<w-2 and 2<=y<h-2) else 0])
        rows.append(row)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b''))

with TemporaryDirectory() as temp, sync_playwright() as p:
    repo=Path(temp)/'IWT';(repo/'docs').mkdir(parents=True)
    rows=['id,類別,審核,使用,路徑,規格,場景或事件,備註','bg_sample,背景,已完成,引擎,art/bg.png,12x18,場景,測試']
    png(repo/'art/bg.png',opaque=True)
    for name in ['nora','vera','mila','laurent','gideon','aurelia']:
        rows.append(f'spr_{name}_01,立繪,已完成,待接入,art/{name}.png,12x18 透明 PNG,{name},測試')
        png(repo/f'art/{name}.png')
    rows.append('missing,音效,尚未製作,待接入,,OGG,場景,測試');(repo/'docs/assets.csv').write_text('\n'.join(rows)+'\n',encoding='utf8')
    chrome=os.environ.get('CHROMIUM_PATH');browser=p.chromium.launch(**({'executable_path':chrome} if chrome else {}),args=['--no-sandbox'])
    ctx=browser.new_context(offline=True,accept_downloads=True,viewport={'width':1400,'height':900});page=ctx.new_page();errors=[];requests=[]
    page.on('pageerror',lambda error:errors.append(str(error)));page.on('request',lambda req:requests.append(req.url));page.on('dialog',lambda dialog:dialog.accept())
    page.goto((root/'editor/assets.html').as_uri());page.locator('#repo').set_input_files(str(repo));page.wait_for_function("document.querySelector('#repo-status').textContent.includes('8 項素材')")
    page.locator('#query').fill('bg_sample');page.locator('.asset-entry').click();page.locator('#as-background').click()
    page.locator('#query').fill('spr_nora');page.locator('.asset-entry').click();page.locator('#add-sprite').click();page.wait_for_selector('.actor')
    page.get_by_label('角色 1 X',exact=True).fill('500');page.get_by_label('角色 1 X',exact=True).press('Tab')
    page.locator('#lineup').click();page.wait_for_function("document.querySelectorAll('.actor').length===6 && !document.querySelector('#export-png').disabled")
    assert page.locator('#stage-check').inner_text().count('僅供預覽')==6
    with page.expect_download() as dl:page.locator('#save-scene').click()
    draft=Path(temp)/'draft.json';dl.value.save_as(draft);payload=json.loads(draft.read_text());assert len(payload['slots'])==6 and payload['background']=='bg_sample'
    assert 'blob:' not in draft.read_text() and 'art/' not in draft.read_text()
    with page.expect_download() as dl:page.locator('#export-png').click()
    preview=Path(temp)/'preview.png';dl.value.save_as(preview);assert struct.unpack('>II',preview.read_bytes()[16:24])==(1280,720)
    page.locator('#clear-slots').click();page.locator('#scene-file').set_input_files(str(draft));page.wait_for_function("document.querySelectorAll('.actor').length===6")
    assert not errors,errors;assert not [q for q in requests if q.startswith(('http:','https:'))],requests
    browser.close()
print('OK B19: offline folder, filters, alpha position, six-character lineup, JSON, 1280x720 PNG')
