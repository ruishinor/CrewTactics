from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread

site = Path(__file__).resolve().parents[1] / "site"
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(site)))
Thread(target=server.serve_forever, daemon=True).start()
try:
    with sync_playwright() as p:
        for engine in (p.chromium, p.webkit):
            browser = engine.launch()
            page = browser.new_page(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.add_init_script('localStorage.setItem("ct:favorites","broken-json")')
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            page.locator(".tile").first.wait_for()
            assert page.locator(".tile").count() == 82
            page.locator('[data-cat="ritual"]').click()
            assert page.locator(".tile").count() == 10
            page.locator("#searchInput").fill("no such card")
            assert page.locator(".tile").count() == 0 and page.locator("#randomBtn").is_disabled()
            page.locator("#searchInput").fill("")
            page.locator("#randomBtn").click()
            assert page.locator("#detailModal").is_visible()
            assert "Ritual" in page.locator("#dockLabel").inner_text()
            page.locator("#dockNext").click()
            assert "Ritual" in page.locator("#dockLabel").inner_text()
            page.locator("#detailFav").click()
            assert page.locator("#detailFav").get_attribute("aria-pressed") == "true"
            page.locator("#dockClose").click()
            page.locator('[data-cat="favorites"]').click()
            assert page.locator(".tile").count() == 1
            page.locator("#viewBtn").click()
            assert page.locator("body").evaluate('(e)=>e.classList.contains("listmode")')
            page.locator('[data-cat="safeguard"]').click()
            assert page.locator(".tile").count() == 16
            page.locator(".tile .list-content .open-card").first.click()
            assert page.locator("#cardTextLabel").inner_text() == "Card text"
            page.locator("#dockClose").click()
            assert not errors, errors
            browser.close()
            print(f"PASS: {engine.name} mobile browse, filter, random, favorites and detail")
finally:
    server.shutdown()
