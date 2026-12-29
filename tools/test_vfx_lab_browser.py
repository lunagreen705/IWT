"""B60 isolated preview lab: actual canvas pixels, reduced state, trace selection and PNG."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with TemporaryDirectory() as temp,sync_playwright() as p:
    chrome=os.environ.get('CHROMIUM_PATH')
    b=p.chromium.launch(**({'executable_path':chrome} if chrome else {}),args=['--no-sandbox'])
    ctx=b.new_context(offline=True,viewport={'width':1440,'height':900},accept_downloads=True)
    page=ctx.new_page();errors=[];requests=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:requests.append(r.url))
    page.goto((ROOT/'editor/vfx.html').as_uri())
    canvas=page.locator('#sample')
    def pixels():return canvas.evaluate('c=>c.toDataURL()')
    page.locator('[data-mode=off]').click()
    off=pixels()
    for mode in ('rain','snow','grain','anomaly','paper_dust','window_light'):
        page.locator('[data-mode='+mode+']').click()
        frame=pixels();assert frame!=off,mode
        page.wait_for_timeout(50);assert pixels()==frame,'static default'
    authored=('nora_observe','nora_reciprocal','aurelia_outward','aurelia_inward')
    distinct=set()
    for mode in authored:
        page.locator('[data-mode='+mode+']').click()
        frame=pixels();assert frame!=off and frame not in distinct
        distinct.add(frame)
        page.locator('[data-actor][value=vera]').check();assert pixels()==frame
        page.locator('[data-actor][value=vera]').uncheck();assert pixels()==frame
        page.locator('#motion').check()
        page.wait_for_function('x=>document.querySelector("#sample").toDataURL()!==x',arg=frame,timeout=2500)
        page.locator('#motion').uncheck();assert pixels()==frame
    page.locator('[data-mode=trace_echo]').click()
    assert pixels()==off and '無留痕' in page.locator('#trace-note').inner_text()
    page.locator('[data-actor][value=vera]').check()
    vera=pixels();assert vera!=off
    page.locator('[data-actor][value=mila]').check()
    both=pixels();assert both!=vera
    page.locator('[data-actor][value=vera]').uncheck()
    assert pixels()!=both and pixels()!=off
    page.locator('#motion').check()
    before=pixels()
    page.wait_for_function('x=>document.querySelector("#sample").toDataURL()!==x',arg=before,timeout=2500)
    page.locator('#motion').uncheck()
    static=pixels();page.wait_for_timeout(350);assert pixels()==static
    with page.expect_download() as d:page.locator('#save').click()
    file=Path(temp)/d.value.suggested_filename
    d.value.save_as(str(file));assert file.read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
    page.locator('#clear').click();assert pixels()==off
    page.set_viewport_size({'width':390,'height':844})
    assert page.locator('html').evaluate('e=>e.scrollWidth<=innerWidth')
    assert not errors,errors
    assert not [x for x in requests if x.startswith(('http:','https:'))]
    b.close()
print('OK B60 lab: eleven real static previews, trace gating, moving/still echo, PNG export, mobile width, no network.')
