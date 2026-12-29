"""Optional real Chromium smoke of the file:// binding workstation."""
import base64
import json
import os
from pathlib import Path
import shutil
import tempfile
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]
PNG=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgaPj/HwAEggJ/59habAAAAABJRU5ErkJggg==")


def main():
    with tempfile.TemporaryDirectory(prefix="iwt-cue-browser-") as tmp:
        root=Path(tmp)
        (root/"editor").mkdir()
        (root/"game/art").mkdir(parents=True)
        for name in ("part1-cues.html","part1-cues.js","part1-cue-reference.js"):
            shutil.copyfile(ROOT/"editor"/name,root/"editor"/name)
        (root/"game/art/classroom.png").write_bytes(PNG)
        with sync_playwright() as p:
            launch={"args":["--no-sandbox"]}
            if os.environ.get("CHROMIUM_PATH"):launch["executable_path"]=os.environ["CHROMIUM_PATH"]
            browser=p.chromium.launch(**launch)
            page=browser.new_page(viewport={"width":1280,"height":850},accept_downloads=True)
            external=[]
            page.on("request",lambda req:external.append(req.url) if req.url.startswith(("http:","https:")) else None)
            page.goto((root/"editor/part1-cues.html").as_uri())
            expect(page.locator("#summary")).to_contain_text("215 條原稿 cue")
            expect(page.locator("#rows article")).to_have_count(215)
            page.select_option("#filter","bindable")
            first=page.locator("#rows article").filter(has_text="scene bg_dos_terminal_black").first
            first.locator("select").select_option("bg_classroom")
            expect(page.locator("#summary")).to_contain_text("1 已綁定")
            page.select_option("#filter","bound")
            expect(page.locator("#rows article")).to_have_count(1)
            page.locator("#rows article button").click()
            expect(page.locator("#preview img")).to_have_js_property("naturalWidth",1)
            page.locator("#folder").set_input_files(str(root))
            asset_count = page.evaluate("window.IWT_PART1_CUES.assets.length")
            assert asset_count >= 1
            expect(page.locator("#folder-status")).to_contain_text(f"選定資料夾內 1 / {asset_count} 核准素材實檔存在")
            with page.expect_download() as d:
                page.click("#export")
            exported=Path(d.value.path()).read_text(encoding="utf8")
            mapping=json.loads(exported)
            assert list(mapping["bindings"].values())==["bg_classroom"]
            assert mapping["version"]==2
            assert mapping["assetWitnesses"]["bg_classroom"]["sha256"]==__import__("hashlib").sha256(PNG).hexdigest()
            bad=json.loads(exported);bad["sourceRevision"]="stale"
            page.locator("#import").set_input_files({"name":"bad.json","mimeType":"application/json","buffer":json.dumps(bad).encode()})
            expect(page.locator("#message")).to_contain_text("版本不符")
            expect(page.locator("#summary")).to_contain_text("1 已綁定")
            page.on("dialog",lambda d:d.accept())
            old=json.loads(exported);old["catalogRevision"]="prior-catalog"
            page.locator("#import").set_input_files({"name":"old.json","mimeType":"application/json","buffer":json.dumps(old).encode()})
            expect(page.locator("#migrate")).to_be_enabled()
            page.click("#migrate")
            expect(page.locator("#message")).to_contain_text("遷移已於草稿核對")
            with page.expect_download() as d:
                page.click("#export")
            migrated=json.loads(Path(d.value.path()).read_text(encoding="utf8"))
            assert migrated==mapping
            old["assetWitnesses"]["bg_classroom"]["sha256"]="0"*64
            page.locator("#import").set_input_files({"name":"changed.json","mimeType":"application/json","buffer":json.dumps(old).encode()})
            page.click("#migrate")
            expect(page.locator("#message")).to_contain_text("SHA256 改變")
            expect(page.locator("#summary")).to_contain_text("1 已綁定")
            page.set_viewport_size({"width":375,"height":812})
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            assert not external, external
            page.click("#reset")
            expect(page.locator("#summary")).to_contain_text("0 已綁定")
            page.locator("#import").set_input_files({"name":"saved.json","mimeType":"application/json","buffer":exported.encode()})
            expect(page.locator("#summary")).to_contain_text("1 已綁定")
            browser.close()
        print("PASS offline Chromium: 215 rows, approved asset select/real PNG preview, v2 export/import, stale refusal, explicit catalog migration, changed bytes refusal, file check, mobile, zero network.")


if __name__=="__main__": main()
