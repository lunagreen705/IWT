"""Chromium smoke for the browser-only production entry point."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

def main():
    with sync_playwright() as playwright:
        executable = os.environ.get("CHROMIUM_PATH")
        kwargs = {"executable_path": executable} if executable else {}
        browser = playwright.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage"], **kwargs)
        try:
            for width, height in [(1280, 900), (390, 844)]:
                page = browser.new_page(viewport={"width": width, "height": height}, offline=True)
                requests = []
                page.on("request", lambda request: requests.append(request.url))
                page.goto((ROOT / "editor/production.html").as_uri(), wait_until="load")
                assert page.get_by_role("heading", name="離線製作中心", exact=True).is_visible()
                assert page.locator(".card").count() == 8
                assert page.locator('a[href="part1-author.html"]').count() == 0
                assert page.get_by_role("link", name="審讀三十章", exact=True).is_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                assert all(not url.startswith(("http:", "https:")) for url in requests)
                page.close()
        finally:
            browser.close()
    print("OK production center, two viewport sizes, offline and no HTTP requests.")

if __name__ == "__main__":
    main()
