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
            expect(page.locator("#detailMeta")).to_contain_text("Ritual")
            page.locator("#dockNext").click()
            expect(page.locator("#detailMeta")).to_contain_text("Ritual")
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
            page.locator(".tile .open-card").click()
            expect(page.locator("#detailContent")).to_contain_text("What did someone teach you")
            page.keyboard.press("Escape")
            expect(page.locator("#detailModal")).not_to_be_visible()
            page.locator("#searchInput").fill("")
            page.locator('[data-cat="all"]').click()
            page.locator("#settingsBtn").click()
            expect(page.locator("#settingsSheet")).to_be_visible()
            page.locator("#settingsClose").click()
            expect(page.locator("#settingsBtn")).to_be_focused()
            # Native card UI: content hierarchy, single controls, reflow and target geometry.
            for width in (320,390,768,1280):
                page.set_viewport_size({"width":width,"height":844})
                for theme in ("dark","light"):
                    page.evaluate("(theme)=>applyTheme(theme)",theme)
                    for view in ("grid","list"):
                        page.evaluate("(view)=>{state.view=view;renderCards();updateViewIcon()}",view)
                        page.locator('[data-cat="all"]').click()
                        assert page.locator(".tile img").count()==0
                        assert page.locator(".tile .open-card").count()==85
                        assert page.locator(".tile .favbtn").count()==85
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                        assert page.locator(".tile").first.locator(".favbtn").evaluate("(b)=>b.offsetWidth>=44&&b.offsetHeight>=44")
                        page.locator('.tile[data-id="ritual-1"] .open-card').click()
                        expect(page.locator("#detailTitle")).to_have_text("Ready in 60")
                        expect(page.locator("#detailContent")).to_contain_text("Aim for regulars to do this without prompting.")
                        expect(page.locator("#detailContent ol li")).to_have_count(5)
                        expect(page.locator("#detailContent h3")).to_have_count(5)
                        expect(page.locator("#detailImg")).not_to_be_visible()
                        assert page.locator("#detailModal button[aria-label='Close card']").count()==1
                        assert page.locator("#detailInner").evaluate("(el)=>el.scrollWidth<=el.clientWidth+1")
                        page.keyboard.press("Escape")
                        expect(page.locator('.tile[data-id="ritual-1"] .open-card')).to_be_focused()
                        evidence=root/"review-evidence"
                        evidence.mkdir(exist_ok=True)
                        page.screenshot(path=str(evidence/f"{engine.name}-{width}-{theme}-{view}.png"))
                        page.locator('.tile[data-id="ritual-1"] .open-card').click()
                        page.screenshot(path=str(evidence/f"{engine.name}-{width}-{theme}-{view}-detail.png"))
                        page.keyboard.press("Escape")
            page.set_viewport_size({"width":390,"height":844})
            page.evaluate("state.view='list';renderCards();updateViewIcon()")
            assert not errors, errors
            # Chromium exercises the service-worker generation with offline reload.
            # WebKit device/service-worker qualification remains separate.
            if engine.name=="chromium":
                page.wait_for_function("Boolean(navigator.serviceWorker.controller)",timeout=120000)
                context.set_offline(True)
                page.reload()
                expect(page.locator(".tile")).to_have_count(85)
                page.locator('[data-cat="ritual"]').click()
                page.locator('.tile[data-id="ritual-11"] .open-card').click()
                expect(page.locator("#detailContent")).to_contain_text("Settle first")
                page.locator("#originalSource summary").click()
                expect(page.locator("#detailImg")).to_be_visible()
                page.wait_for_function("document.querySelector('#detailImg').complete && document.querySelector('#detailImg').naturalWidth > 0")
                context.set_offline(False)
            browser.close()
            print(f"PASS: {engine.name} mobile interactions, alias migration, search, focus"+("; offline reload" if engine.name=="chromium" else ""))
finally:
    server.shutdown()
