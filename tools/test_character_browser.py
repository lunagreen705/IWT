"""Optional Chromium/Playwright test of character atlas, head crop, palette and B19 handoff."""
import json,os,struct,zlib
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
def png(path,w,h):
    path.parent.mkdir(parents=True,exist_ok=True)
    def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    data=b''.join(b'\0'+bytes([32,96,128,255])*w for _ in range(h))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(data))+chunk(b'IEND',b''))
with TemporaryDirectory() as temp,sync_playwright() as p:
    d=Path(temp);repo=d/'IWT';(repo/'docs').mkdir(parents=True);rows=['id,類別,審核,使用,路徑,規格,場景或事件,備註']
    for name in ['nora','vera','mila','laurent','gideon','aurelia']:
        png(repo/f'art/{name}.png',6,8);rows.append(f'spr_{name}_01,立繪,已完成,待接入,art/{name}.png,6x8 透明 PNG,{name},測試')
    png(repo/'art/atlas.png',12,8);rows.append('vera_01_03,立繪,已完成,引擎,art/atlas.png,12x8,維拉,圖集');(repo/'docs/assets.csv').write_text('\n'.join(rows)+'\n',encoding='utf8')
    chrome=os.environ.get('CHROMIUM_PATH');b=p.chromium.launch(**({'executable_path':chrome} if chrome else {}),args=['--no-sandbox']);ctx=b.new_context(offline=True,viewport={'width':1400,'height':900},accept_downloads=True);page=ctx.new_page();errs=[];req=[];page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:req.append(r.url));page.on('dialog',lambda d:d.accept());page.goto((root/'editor/characters.html').as_uri());page.locator('#root-file').set_input_files(str(repo));page.wait_for_function("document.querySelector('#status').textContent.includes('7 項')");page.locator('#cast').click();assert page.locator('#roster button').count()==6;page.locator('#roster button').nth(1).click();page.wait_for_function("document.querySelector('#preview').width===6");assert page.get_by_label('設定身高 cm（可空白）',exact=True).input_value()==''
    page.get_by_label('頭像來源',exact=True).select_option('vera_01_03');page.wait_for_selector('#crop-tools input');page.get_by_label('第幾格（1 起算）',exact=True).fill('2');page.get_by_role('button',name='套用圖集格').click();page.wait_for_function("document.querySelector('#preview').width===4");page.locator('#sample').click();rect=page.locator('#preview').bounding_box();page.mouse.click(rect['x']+rect['width']/2,rect['y']+rect['height']/2);assert page.locator('.palette-row input[type=color]').input_value()=='#206080'
    with page.expect_download() as saved:page.locator('#png').click()
    path=d/'crop.png';saved.value.save_as(path);assert struct.unpack('>II',path.read_bytes()[16:24])==(4,8)
    with page.expect_download() as saved:page.locator('#composition').click()
    path=d/'comp.json';saved.value.save_as(path);comp=json.loads(path.read_text());assert comp['slots'][0]['asset']=='spr_vera_01' and comp['slots'][0]['height']==440
    with page.expect_download() as saved:page.locator('#save').click()
    path=d/'profiles.json';saved.value.save_as(path);profiles=json.loads(path.read_text());assert profiles['characters'][1]['portrait']['crop']=={'x':4,'y':0,'w':4,'h':8};assert profiles['characters'][1]['heightCm'] is None;assert 'art/atlas.png' not in path.read_text();page.locator('#profile-file').set_input_files(str(path));page.wait_for_function("document.querySelectorAll('#roster button').length===6");assert not errs,errs;assert not [r for r in req if r.startswith(('http:','https:'))],req;b.close()
print('OK character browser: local assets, six profiles, no invented heights, atlas crop, sample, PNG, B19 layout and JSON.')
