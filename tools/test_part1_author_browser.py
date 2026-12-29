"""Real offline Chromium author workflow. Requires Playwright and a local Chromium."""
import json
import os
from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright

import part1_author as author


def main():
    with sync_playwright() as pw, tempfile.TemporaryDirectory(prefix="iwt-author-browser-") as temp:
        temp=Path(temp)
        opts={"args":["--no-sandbox","--disable-dev-shm-usage","--disable-gpu"]}
        if os.getenv("CHROMIUM_PATH"):
            opts["executable_path"]=os.environ["CHROMIUM_PATH"]
        browser=pw.chromium.launch(**opts)
        ctx=browser.new_context(viewport={"width":1440,"height":900},accept_downloads=True)
        page=ctx.new_page()
        errors=[];requests=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("request",lambda r:requests.append(r.url))
        page.on("dialog",lambda d:d.accept())
        page.goto(author.HTML.as_uri())
        assert page.locator(".chap").count()==15
        assert page.locator("#chapter-title").inner_text()=="中央教務終端 04-B"
        assert not page.locator(".block[data-kind=direction]:visible").count()
        active=author.active_opening()
        if active:
            assert page.locator("#show-cues").is_disabled() and page.locator("#add").is_disabled()
            assert page.locator(".block textarea[readonly]").count()==72
            assert page.locator(".block textarea").evaluate_all("xs=>xs.map(x=>x.value)")==active["pages"]
            assert "0.10" in page.locator("#pov").inner_text()
            page.locator("#start-preview").click()
            assert page.locator("#pos").inner_text()=="1 / 72"
            page.locator("#next-page").click()
            assert page.locator("#reading").inner_text()==active["pages"][1]
        else:
            page.locator("#show-cues").check()
            assert page.locator(".block[data-kind=direction]:visible textarea[readonly]").count()>10
            page.locator("#show-cues").uncheck()
        page.locator("#search").fill("銅質膠囊")
        assert page.locator(".block:visible").count()==(sum("銅質膠囊" in p for p in active["pages"]) if active else 2)
        page.locator("#search").clear()
        # All authored menus expose both choices and path responses. Nothing changes flags.
        source=author.loads(author.SOURCE.read_text(encoding="utf8"))
        total=0
        for i,c in enumerate(source["chapters"]):
            menus=sum(x["kind"]=="menu" for x in c["blocks"])
            if not menus:continue
            page.locator(".chap").nth(i).click()
            page.locator("#start-preview").click()
            for _ in range(300):
                choices=page.locator("#choices button")
                if choices.count():
                    assert choices.count()==2
                    for branch in [1,0]:
                        page.locator("#choices button").nth(branch).click()
                        assert page.locator("#reading").inner_text().strip()
                        if branch==1:page.locator("#prev-page").click()
                    total+=1;menus-=1
                    if not menus:break
                elif page.locator("#next-page").is_enabled():page.locator("#next-page").click()
                else:break
            assert menus==0,c["title"]
        assert total==9,total
        page.locator(".chap").nth(1).click()
        body=page.locator(".block[data-kind=narration] textarea").first
        old=body.input_value();body.fill(old+"【驗收修訂】")
        menu=page.locator(".block[data-kind=menu]").first
        prompt=menu.locator("textarea").first
        old_prompt=prompt.input_value();prompt.fill(old_prompt+"【選項修訂】")
        page.locator(".chap").nth(13).click()
        page.locator(".chap").nth(1).click()
        assert body.input_value().endswith("【驗收修訂】")
        assert prompt.input_value().endswith("【選項修訂】")
        page.locator("#validate").evaluate("(e)=>e.click()")
        assert "檢查通過" in page.locator("#validation").inner_text()
        with page.expect_download() as dl:
            page.locator("#save").click()
        html=temp/"saved.html";dl.value.save_as(html)
        html_source=author.read_revision(html)
        author.validate_revision(source,html_source)
        assert "【驗收修訂】" in json.dumps(html_source,ensure_ascii=False)
        assert "【選項修訂】" in json.dumps(html_source,ensure_ascii=False)
        with page.expect_download() as dl:
            page.locator("#json").evaluate("(e)=>e.click()")
        jsonpath=temp/"saved.json";dl.value.save_as(jsonpath)
        loaded=author.read_revision(jsonpath);author.validate_revision(source,loaded)
        assert loaded["chapters"]==html_source["chapters"]
        with page.expect_download() as dl:
            page.locator("#export").click()
        txt=temp/"稿件.txt";dl.value.save_as(txt)
        assert "【驗收修訂】" in txt.read_text(encoding="utf8")
        if active: assert "\n\n".join(active["pages"]) in txt.read_text(encoding="utf8")
        # Opening saved HTML and importing JSON into a fresh original both work.
        p2=browser.new_context().new_page();p2.on("dialog",lambda d:d.accept())
        p2.goto(html.as_uri());p2.locator(".chap").nth(1).click()
        assert p2.locator(".block[data-kind=narration] textarea").first.input_value().endswith("【驗收修訂】")
        p3=browser.new_context().new_page();p3.on("dialog",lambda d:d.accept())
        p3.goto(author.HTML.as_uri());p3.locator("#import-file").set_input_files(str(jsonpath))
        p3.locator(".toast").wait_for();assert "成功載入" in p3.locator(".toast").inner_text()
        p3.locator(".chap").nth(1).click()
        assert p3.locator(".block[data-kind=narration] textarea").first.input_value().endswith("【驗收修訂】")
        # A new, blank unsaved paragraph survives reload but cannot export as a production JSON.
        page.locator("#add").click();page.wait_for_timeout(350);page.reload()
        page.locator(".chap").nth(1).click()
        assert page.locator(".block[data-kind=narration] textarea").last.input_value()==""
        page.locator("#validate").evaluate("(e)=>e.click()")
        assert "尚不能交付" in page.locator("#validation").inner_text()
        page.set_viewport_size({"width":390,"height":844})
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
        assert all(r.startswith("file:") for r in requests),requests
        assert not errors,errors
        print("PASS Chromium: 14 chapters + appendix, 9 A/B menus, edit and save HTML, JSON/TXT export, JSON reimport, invalid draft restore, zero external requests, mobile layout")
        browser.close()

if __name__=="__main__":
    main()
