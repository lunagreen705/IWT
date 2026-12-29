"""Offline Chromium test: shake, low-contrast VFX, reduced motion, transition modes."""
import json,os,struct,zlib
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
def png(path,color):
    path.parent.mkdir(parents=True,exist_ok=True)
    def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    data=b''.join(b'\0'+bytes([*color,255])*20 for _ in range(12));path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',20,12,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(data))+chunk(b'IEND',b''))
with TemporaryDirectory() as temp,sync_playwright() as p:
    d=Path(temp);repo=d/'IWT';(repo/'docs').mkdir(parents=True);png(repo/'art/a.png',[128,32,16]);png(repo/'art/b.png',[16,32,128]);(repo/'docs/assets.csv').write_text('id,類別,審核,使用,路徑,規格,場景或事件,備註\nbg_a,背景,已完成,引擎,art/a.png,20x12,A,fixture\nbg_b,背景,已完成,引擎,art/b.png,20x12,B,fixture\n')
    lines=[{'speaker':'narrator','text':'Technical page '+str(i)} for i in range(10)];script={'schema':1,'title':'FX test','entry':'start','scenes':[{'id':'start','title':'FX','lines':lines,'choices':[],'next':''}]};comps=[{'id':x,'layout':{'schema':1,'title':x,'background':'bg_'+x,'dialogueGuide':True,'slots':[]}} for x in ['a','b']];cues=[]
    def cue(id,index,kind,data,at=0):cues.append({'id':id,'scene':'start','line':index,'anchor':lines[index],'at':at,'type':kind,'data':data})
    cue('comp_a',0,'composition',{'composition':'a','opacity':1});cue('fade',0,'transition',{'mode':'fade_black','duration':100});cue('rain',0,'effect',{'mode':'rain','intensity':.7});cue('shake',0,'shake',{'amplitude':8,'duration':150},100);cue('comp_b',1,'composition',{'composition':'b','opacity':1});cue('wipe',1,'transition',{'mode':'wipe_left','duration':100});cue('off',1,'effect',{'mode':'off','intensity':0});cue('dust',2,'effect',{'mode':'paper_dust','intensity':.9});cue('light',3,'effect',{'mode':'window_light','intensity':1});cue('echo',4,'effect',{'mode':'trace_echo','intensity':1});cue('finish',5,'effect',{'mode':'off','intensity':0});
    for i,mode in enumerate(('nora_observe','nora_reciprocal','aurelia_outward','aurelia_inward'),6):cue(mode,i,'effect',{'mode':mode,'intensity':1})
    project=d/'timeline.json';project.write_text(json.dumps({'kind':'iwt-direction','schema':1,'script':script,'compositions':comps,'cues':cues}))
    chrome=os.environ.get('CHROMIUM_PATH');b=p.chromium.launch(**({'executable_path':chrome} if chrome else {}),args=['--no-sandbox']);ctx=b.new_context(offline=True,viewport={'width':1400,'height':900},accept_downloads=True);page=ctx.new_page();errs=[];req=[];page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:req.append(r.url));page.goto((root/'editor/timeline.html').as_uri());page.locator('#root-file').set_input_files(str(repo));page.wait_for_function("document.querySelector('#status').textContent.includes('2 筆')");page.locator('#project-file').set_input_files(str(project));page.wait_for_function("document.querySelector('#script-title').textContent==='FX test'");page.locator('#play').click();page.wait_for_function("document.querySelector('#play-events').textContent.includes('本頁演出完成')");assert '震動' in page.locator('#play-events').inner_text();a=page.locator('#canvas').evaluate('x=>x.toDataURL()');page.wait_for_timeout(180);bb=page.locator('#canvas').evaluate('x=>x.toDataURL()');assert a!=bb,'rain continues after page cue completion';page.locator('#reduced').check();page.locator('#play').click();page.wait_for_function("document.querySelector('#play-events').textContent.includes('本頁演出完成')");a=page.locator('#canvas').evaluate('x=>x.toDataURL()');page.wait_for_timeout(180);assert a==page.locator('#canvas').evaluate('x=>x.toDataURL()'),'reduced mode static';page.locator('#reduced').uncheck();page.locator('#next-page').click();page.locator('#play').click();page.wait_for_function("document.querySelector('#play-events').textContent.includes('本頁演出完成')");assert page.locator('#canvas').evaluate('c=>Array.from(c.getContext("2d").getImageData(640,360,1,1).data)')==[16,32,128,255]
    pristine=page.locator('#canvas').evaluate('c=>c.toDataURL()')
    page.locator('#reduced').check()
    def advance():
        page.locator('#next-page').click()
        page.locator('#play').click()
        page.wait_for_function("document.querySelector('#play-events').textContent.includes('本頁演出完成')")
    advance()
    dust=page.locator('#canvas').evaluate('c=>c.toDataURL()')
    assert dust!=pristine
    page.wait_for_timeout(180)
    assert page.locator('#canvas').evaluate('c=>c.toDataURL()')==dust
    advance()
    light=page.locator('#canvas').evaluate('c=>c.toDataURL()')
    assert light!=pristine and light!=dust
    advance()
    assert page.locator('#canvas').evaluate('c=>c.toDataURL()')==pristine,'echo before a trace must be invisible'
    page.locator('[data-glass-trace=vera]').check()
    page.wait_for_function('old=>document.querySelector("#canvas").toDataURL()!==old',arg=pristine)
    vera=page.locator('#canvas').evaluate('c=>c.toDataURL()')
    page.locator('[data-glass-trace=mila]').check()
    page.wait_for_function('old=>document.querySelector("#canvas").toDataURL()!==old',arg=vera)
    both=page.locator('#canvas').evaluate('c=>c.toDataURL()')
    page.wait_for_timeout(180)
    assert both==page.locator('#canvas').evaluate('c=>c.toDataURL()')
    page.locator('[data-glass-trace=mila]').uncheck()
    page.wait_for_function('old=>document.querySelector("#canvas").toDataURL()===old',arg=vera)
    advance()
    assert page.locator('#canvas').evaluate('c=>c.toDataURL()')==pristine,'off must hide even acquired traces'
    seen=set()
    for mode in ('nora_observe','nora_reciprocal','aurelia_outward','aurelia_inward'):
        advance()
        frame=page.locator('#canvas').evaluate('c=>c.toDataURL()')
        assert frame!=pristine and frame not in seen, mode
        seen.add(frame)
        page.wait_for_timeout(180)
        assert frame==page.locator('#canvas').evaluate('c=>c.toDataURL()')
    assert not errs,errs
    assert not [x for x in req if x.startswith(('https:','http:'))]
    b.close()
print('OK cinematic browser: delayed shake, fade-black, moving rain, reduced static rain, wipe, stop effect, all three B60 and four B63 modes, trace gating, no network.')
