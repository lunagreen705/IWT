"""Optional offline Chromium/Playwright B20 smoke test. Uses synthetic test media."""
import json
import os
import struct
import wave
import zlib
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]

def png(path):
    def chunk(kind, data):
        return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
    path.parent.mkdir(parents=True,exist_ok=True)
    data=b''.join(b'\x00'+b'\x80\x40\x20\xff'*20 for _ in range(12))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',20,12,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(data))+chunk(b'IEND',b''))

with TemporaryDirectory() as temp, sync_playwright() as p:
    directory=Path(temp);repo=directory/'test_repo';(repo/'docs').mkdir(parents=True)
    (repo/'docs/assets.csv').write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\nbg_sample,背景,已完成,引擎,art/bg.png,20x12,場景,測試\nsfx_sample,音效,已完成,引擎,art/silence.wav,PCM,場景,測試\n',encoding='utf8')
    png(repo/'art/bg.png')
    # Silent technical test fixture, not production music or sound design.
    with wave.open(str(repo/'art/silence.wav'),'wb') as audio:audio.setnchannels(1);audio.setsampwidth(2);audio.setframerate(8000);audio.writeframes(b'\0'*1600)
    script={'schema':1,'title':'測試稿','entry':'start','scenes':[{'id':'start','title':'場次','lines':[{'speaker':'nora','text':'測試第一句'},{'speaker':'vera','text':'測試第二句'}],'choices':[],'next':''}]}
    script_path=directory/'script.json';script_path.write_text(json.dumps(script,ensure_ascii=False),encoding='utf8')
    layout_path=directory/'layout.json';layout_path.write_text(json.dumps({'schema':1,'title':'測試構圖','background':'bg_sample','dialogueGuide':True,'slots':[]},ensure_ascii=False),encoding='utf8')
    chrome=os.environ.get('CHROMIUM_PATH');b=p.chromium.launch(**({'executable_path':chrome} if chrome else {}),args=['--no-sandbox']);ctx=b.new_context(offline=True,accept_downloads=True,viewport={'width':1400,'height':900});page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda req:requests.append(req.url));page.on('dialog',lambda d:d.accept())
    page.goto((root/'editor/timeline.html').as_uri());page.locator('#opening').click();assert page.locator('#pages button').count()==72;page.locator('#pages button').nth(53).click();assert '54/72' in page.locator('#page-no').inner_text();page.locator('#reduced').check();page.locator('#play').click();page.wait_for_function("document.querySelector('#play-events').textContent.includes('本頁演出完成')");assert 'sfx_glass' in page.locator('#play-events').inner_text();page.locator('#next-page').click();page.locator('#play').click();page.wait_for_function("document.querySelector('#play-events').textContent.includes('本頁演出完成')");assert 'sfx_glass' not in page.locator('#play-events').inner_text();
    page.locator('#new-project').click();page.locator('#root-file').set_input_files(str(repo));page.wait_for_function("document.querySelector('#status').textContent.includes('2 筆')");page.locator('#script-file').set_input_files(str(script_path));page.wait_for_function("document.querySelector('#script-title').textContent==='測試稿'");page.locator('#layout-file').set_input_files(str(layout_path));page.wait_for_selector('.layout-card');page.locator('[data-add=composition]').click();page.locator('[data-add=camera]').click();page.get_by_label('倍率',exact=True).fill('1.2');page.get_by_label('倍率',exact=True).press('Tab');page.locator('[data-add=transition]').click();page.locator('[data-add=audio]').click();page.get_by_label('聲音素材',exact=True).select_option('sfx_sample');page.locator('.cue-card').last.get_by_label('開始 ms',exact=True).fill('50');page.locator('.cue-card').last.get_by_label('開始 ms',exact=True).press('Tab');
    page.locator('#play').click();page.wait_for_function("document.querySelector('#play-events').textContent.includes('本頁演出完成')");assert '0.050s' in page.locator('#play-events').inner_text();assert page.locator('#canvas').evaluate("c=>c.getContext('2d').getImageData(640,360,1,1).data[0]")==128
    with page.expect_download() as saved:page.locator('#save-project').click()
    path=directory/'timeline.json';saved.value.save_as(path);data=json.loads(path.read_text());assert len(data['cues'])==4 and data['cues'][-1]['at']==50;assert data['cues'][0]['anchor']['text']=='測試第一句'
    script['scenes'][0]['lines'][0]['text']='已修訂';script_path.write_text(json.dumps(script,ensure_ascii=False),encoding='utf8');page.locator('#script-file').set_input_files(str(script_path));page.wait_for_function("document.querySelector('#checks').textContent.includes('重新綁定')");assert page.locator('#orphans .layout-card').count()==4
    page.locator('#orphans').get_by_role('button',name='綁定到此頁').first.click();assert page.locator('#orphans .layout-card').count()==3;page.locator('#project-file').set_input_files(str(path));page.wait_for_function("document.querySelector('#orphans .layout-card')===null");assert not errors,errors;assert not [u for u in requests if u.startswith(('https:','http:'))],requests;b.close()
print('OK B20 browser: 04-B page 54/55 no repeat, script+layout import, cue scheduling, canvas, silent audio cue, JSON, rebind, offline.')
