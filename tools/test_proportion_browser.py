"""Offline approved proportions UI: only stature updates for existing roles."""
import json,os,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage'])
        page=browser.new_page(accept_downloads=True);page.on('dialog',lambda d:d.accept());errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((ROOT/'editor/workspace.html').as_uri());page.locator('#seed-profiles').click()
        page.locator('[data-tool=characters]').click();page.wait_for_function("!document.getElementById('collect').disabled")
        frame=page.frame_locator('#frame');assert frame.get_by_label('設定身高 cm（可空白）').input_value()=='162'
        assert '6.8／5.7' in frame.locator('#base').inner_text()
        frame.get_by_label('構圖可見高度 px').fill('399');frame.get_by_label('構圖可見高度 px').press('Tab')
        frame.get_by_label('設定身高 cm（可空白）').fill('160');frame.get_by_label('設定身高 cm（可空白）').press('Tab')
        frame.get_by_label('角色整體備註').fill('Preserved technical note');frame.get_by_label('角色整體備註').press('Tab')
        page.locator('[data-tool=script]').click();page.wait_for_function("!document.getElementById('collect').disabled")
        page.locator('#apply-proportions').click()
        assert '套用 6' in page.locator('#status').inner_text()
        with page.expect_download() as event:page.locator('#save').click()
        f=Path(temp)/'draft.json';event.value.save_as(f);data=json.loads(f.read_text())
        assert data['profiles']['characters'][0]['heightCm']==162 and data['profiles']['characters'][0]['headRatios']==[6.8,5.7]
        assert data['profiles']['characters'][0]['previewHeight']==399 and data['profiles']['characters'][0]['notes']=='Preserved technical note'
        assert not errors,errors;browser.close()
    print('OK proportion browser: approved height/ratios applied without overriding placement, note, or artwork.')
if __name__=='__main__':main()
