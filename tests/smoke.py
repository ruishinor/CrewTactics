from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
root = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(root/"dist")))
Thread(target=server.serve_forever,daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/"
try:
    with sync_playwright() as p:
        for engine in (p.chromium,p.webkit):
            browser = engine.launch()
            context = browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            page = context.new_page()
            errors = []
            page.on("pageerror",lambda error: errors.append(str(error)))
            page.goto(url)
            expect(page.locator(".tile")).to_have_count(85)
            page.evaluate('localStorage.setItem("ct:favorites","broken-json")')
            page.reload()
            expect(page.locator(".tile")).to_have_count(85)
            page.locator('[data-cat="ritual"]').click()
            expect(page.locator(".tile")).to_have_count(11)
            page.locator("#searchInput").fill("no such card")
            expect(page.locator(".tile")).to_have_count(0)
            expect(page.locator("#randomBtn")).to_be_disabled()
            page.locator("#searchInput").fill("")
            page.locator("#randomBtn").click()
            expect(page.locator("#detailModal")).to_be_visible()
            expect(page.locator("#dockLabel")).to_contain_text("Ritual")
            page.locator("#dockNext").click()
            expect(page.locator("#dockLabel")).to_contain_text("Ritual")
            page.locator("#detailFav").click()
            expect(page.locator("#detailFav")).to_have_attribute("aria-pressed","true")
            page.locator("#dockClose").click()
            page.locator('[data-cat="favorites"]').click()
            expect(page.locator(".tile")).to_have_count(1)
            page.evaluate('localStorage.setItem("ct:favorites",JSON.stringify(["social-8","social-15","legacy-ritual-4","legacy-ritual-5"]))')
            page.reload()
            page.locator('[data-cat="favorites"]').click()
            expect(page.locator(".tile")).to_have_count(3)
            for ident in ("social-15","ritual-11","safeguard-2"):
                expect(page.locator(f'.tile[data-id="{ident}"]')).to_have_count(1)
            page.locator("#viewBtn").click()
            expect(page.locator("body")).to_have_class(__import__("re").compile("listmode"))
            page.locator('[data-cat="social"]').click()
            expect(page.locator(".tile")).to_have_count(18)
            page.locator("#searchInput").fill("Something Someone Taught Me")
            expect(page.locator(".tile")).to_have_count(1)
            expect(page.locator(".tile")).to_have_attribute("data-id","social-19")
            page.locator(".tile .list-content .open-card").click()
            expect(page.locator("#cardTextLabel")).to_have_text("Card text")
            page.keyboard.press("Escape")
            expect(page.locator("#detailModal")).not_to_be_visible()
            page.locator("#searchInput").fill("")
            page.locator('[data-cat="all"]').click()
            page.locator("#settingsBtn").click()
            expect(page.locator("#settingsSheet")).to_be_visible()
            page.locator("#settingsClose").click()
            expect(page.locator("#settingsBtn")).to_be_focused()
            assert not errors, errors
            # Chromium exercises the service-worker generation with offline reload.
            # WebKit device/service-worker qualification remains separate.
            if engine.name=="chromium":
                page.wait_for_function("Boolean(navigator.serviceWorker.controller)",timeout=120000)
                context.set_offline(True)
                page.reload()
                expect(page.locator(".tile")).to_have_count(85)
                page.locator('[data-cat="ritual"]').click()
                page.locator('.tile[data-id="ritual-11"] .list-content .open-card').click()
                expect(page.locator("#detailImg")).to_be_visible()
                page.wait_for_function("document.querySelector('#detailImg').complete && document.querySelector('#detailImg').naturalWidth > 0")
                context.set_offline(False)
            browser.close()
            print(f"PASS: {engine.name} mobile interactions, alias migration, search, focus"+("; offline reload" if engine.name=="chromium" else ""))
finally:
    server.shutdown()
