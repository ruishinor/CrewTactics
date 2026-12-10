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
            expect(page.locator("#viewLabel")).to_have_text("Grid")
            expect(page.locator("body")).to_have_class(__import__("re").compile("listmode"))
            page.locator('[data-cat="social"]').click()
            expect(page.locator(".tile")).to_have_count(18)
            expect(page.locator("#subtypeSelect")).to_be_visible()
            page.locator("#subtypeSelect").select_option("reflection")
            expect(page.locator(".tile")).to_have_count(10)
            page.locator("#subtypeSelect").select_option("all")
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
                        assert page.evaluate("""() => {
                            const rows=new Map();
                            return [...document.querySelectorAll('.tile')].every(e=>{
                                const r=e.getBoundingClientRect(), h=e.querySelector('.tile-header'), a=h.querySelector('.open-card'), f=h.querySelector('.favbtn'), m=e.querySelector('.card-meta'), d=e.querySelector('.tile-description');
                                const A=a.getBoundingClientRect(),F=f.getBoundingClientRect(),H=h.getBoundingClientRect();
                                const k=Math.round(r.top), equal=!rows.has(k)||Math.abs(rows.get(k)-r.bottom)<=1;
                                rows.set(k,r.bottom);
                                const c=CARDS.find(c=>c.id===e.dataset.id), color=getComputedStyle(e).backgroundColor;
                                const expected=c.color.slice(1).match(/../g).map(x=>parseInt(x,16)).join(', ');
                                const M=m.getBoundingClientRect(), compactList=state.view==='list'&&innerWidth>560;
                                return equal&&A.right<=F.left+1&&F.width>=44&&F.height>=44&&
                                  // Established column structure: tracks never fall below 270px unless the viewport is narrower.
                                  (r.width>=Math.min(270,e.parentElement.clientWidth)-1)&&
                                  // Compact list: title, metadata column and favorite share one row without overlap.
                                  (compactList?A.right<=M.left+1&&M.right<=F.left+1&&r.height<=Math.max(A.height,M.height,F.height)+12:
                                    Math.abs(M.width-H.width)<=1)&&
                                  (state.view==='list'?getComputedStyle(d).display==='none':Math.abs(d.getBoundingClientRect().width-H.width)<=1)&&
                                  [e,h,a,m,d].every(x=>x.scrollWidth<=x.clientWidth+1)&&
                                  color==='rgb('+expected+')'&&d.textContent===cardPreview(c)&&d.textContent.length>0;
                            });
                        }"""), (engine.name,width,theme,view)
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
            # All active content must render natively, not just a representative Ritual card.
            page.evaluate("state.cat='all';state.subtype='all';state.query='';renderAll()")
            assert page.evaluate("""() => CARDS.every(c=>{
                openDetail(c.id);
                const headings=[...document.querySelectorAll('#detailContent h3')].map(x=>x.textContent.toLowerCase());
                const reader=document.querySelector('#detailInner'), body=document.querySelector('#detailBody');
                const expected=c.dark.slice(1).match(/../g).map(x=>parseInt(x,16)).join(', ');
                return getComputedStyle(reader).backgroundColor==='rgb('+expected+')' && reader.scrollWidth<=reader.clientWidth+1 && body.scrollWidth<=body.clientWidth+1 &&
                  document.querySelector('#detailTitle').textContent===c.title &&
                  ['introduction','when to use','steps','tips','origin'].every(x=>headings.includes(x)) &&
                  document.querySelector('#detailContent > :first-child').matches('p.card-hook') &&
                  document.querySelectorAll('#detailContent .card-hook').length===1 &&
                  document.querySelectorAll('#detailContent ol li').length>0 &&
                  !document.querySelector('#detailImg').getAttribute('src');
            })""")
            page.keyboard.press("Escape")
            # Contrast: text colors against the nearest opaque ancestor, on both themes.
            contrast_check = r"""selectors => {
                const rgb=s=>(s.match(/[\d.]+/g)||[]).map(Number);
                const lum=a=>a.slice(0,3).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4)
                  .reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0);
                return selectors.map(sel=>{
                  const e=document.querySelector(sel); const fg=rgb(getComputedStyle(e).color);
                  let p=e,bg;while(p){bg=rgb(getComputedStyle(p).backgroundColor);if(bg.length===3||bg[3]===1)break;p=p.parentElement;}
                  if(!p)return [sel,0];
                  const x=lum(fg),y=lum(bg);return [sel,(Math.max(x,y)+.05)/(Math.min(x,y)+.05)];
                });
            }"""
            for width in (320,390,1280):
                page.set_viewport_size({"width":width,"height":844})
                for theme in ("dark","light"):
                    page.evaluate("(theme)=>applyTheme(theme)",theme)
                    page.evaluate("state.view='grid';renderCards();updateViewIcon()")
                    for selector,ratio in page.evaluate(contrast_check,[".tile-heading",".tile .card-meta",".tile-description",".chip.active","#resultLabel"]):
                        assert ratio>=4.5,(selector,theme,ratio)
                    page.locator('[data-cat="social"]').click()
                    if width>560:
                        expect(page.locator("#subtypeSelect")).not_to_be_visible()
                        page.locator('[data-sub="reflection"]').click()
                        expect(page.locator(".tile")).to_have_count(10)
                        page.locator('[data-sub="all"]').click()
                    page.screenshot(path=str(evidence/f"{engine.name}-{width}-{theme}-social.png"))
                    page.locator('.tile[data-id="social-22"] .open-card').click()
                    expect(page.locator("#detailContent")).to_contain_text("No decision about staying is required.")
                    for selector,ratio in page.evaluate(contrast_check,["#detailTitle","#detailMeta","#detailContent","#dockLabel"]):
                        assert ratio>=4.5,(selector,theme,ratio)
                    page.locator("#detailBody").focus()
                    page.keyboard.press("End")
                    page.locator("#detailBody").evaluate("(e)=>e.scrollTop=e.scrollHeight")
                    assert page.locator("#dockClose").evaluate("(e)=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight;}")
                    page.screenshot(path=str(evidence/f"{engine.name}-{width}-{theme}-long-detail-bottom.png"))
                    page.locator("#dockClose").click()
                    page.locator("#settingsBtn").click()
                    page.screenshot(path=str(evidence/f"{engine.name}-{width}-{theme}-settings.png"))
                    page.locator("#aboutBtn").click()
                    assert page.locator("#aboutSheet .sheet-card").evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
                    page.screenshot(path=str(evidence/f"{engine.name}-{width}-{theme}-about.png"))
                    page.keyboard.press("Escape")
                    page.locator("#searchInput").fill("no such card")
                    expect(page.locator("#emptyMessage")).to_be_visible()
                    page.locator("#resetFilters").click()
                    expect(page.locator(".tile")).to_have_count(85)
            # Category focus restoration must not steal focus from a subsequent interaction.
            assert page.evaluate("""async()=> {
                document.querySelector('[data-cat="social"]').click();
                const title=document.querySelector('[data-id="social-1"] .open-card');
                title.focus();
                const initial=document.activeElement===title;
                await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
                return initial && document.activeElement===title;
            }""")
            # Small filtered sets retain track width; Social focus and list/grid share the same containment.
            for width in (320,390,768,1280):
                page.set_viewport_size({"width":width,"height":844})
                page.evaluate("state.cat='all';state.subtype='all';state.query='';state.view='grid';renderAll();updateViewIcon()")
                ordinary=page.locator(".tile").first.bounding_box()["width"]
                page.locator("#searchInput").fill("Put the Glass Down")
                expect(page.locator(".tile")).to_have_count(1)
                assert abs(page.locator(".tile").first.bounding_box()["width"]-ordinary)<=1
                page.locator("#searchInput").fill("")
                page.locator('[data-cat="social"]').click()
                if width<=560:
                    page.locator("#subtypeSelect").select_option("reflection")
                else:
                    page.locator('[data-sub="reflection"]').click()
                tile=page.locator('.tile[data-id="social-1"]')
                for view in ("grid","list"):
                    page.evaluate("(view)=>{state.view=view;renderCards();updateViewIcon()}",view)
                    tile.locator(".open-card").focus()
                    expect(tile.locator(".open-card")).to_be_focused()
                    assert tile.evaluate("(e)=>[e,...e.querySelectorAll('.tile-header,.open-card,.card-meta')].every(x=>x.scrollWidth<=x.clientWidth+1)")
                    # The focused title control (and so its focus ring) hugs the one-line title rather than spanning the header.
                    assert tile.locator(".open-card").evaluate("(a)=>{const t=document.createRange();t.selectNodeContents(a);return a.getBoundingClientRect().width<=t.getBoundingClientRect().width+1}"),(width,view)
                page.evaluate("state.view='grid';renderCards();updateViewIcon()")
                tile.locator(".open-card").focus()
                page.screenshot(path=str(evidence/f"{engine.name}-{width}-social-focus.png"))
            page.evaluate("state.cat='all';state.subtype='all';state.query='';renderAll()")
            # 200% root text size and 320px width: functional reflow, not zoom certification.
            page.set_viewport_size({"width":320,"height":844})
            page.evaluate("document.documentElement.style.fontSize='200%'")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
            # Enlarged text keeps the established desktop column structure without clipping or overflow.
            page.set_viewport_size({"width":1280,"height":844})
            assert page.evaluate("new Set([...document.querySelectorAll('.tile')].map(e=>Math.round(e.getBoundingClientRect().left))).size")==3
            assert page.evaluate("[...document.querySelectorAll('.tile,.open-card,.card-meta,.tile-description')].every(e=>e.scrollWidth<=e.clientWidth+1)")
            page.set_viewport_size({"width":320,"height":844})
            page.locator('.tile[data-id="leadership-5"] .open-card').click()
            assert page.locator("#detailInner").evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
            assert page.locator("#detailBody").evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
            page.screenshot(path=str(evidence/f"{engine.name}-320-200percent-detail.png"))
            page.keyboard.press("Escape")
            page.evaluate("document.documentElement.style.fontSize=''")
            # Text spacing override and category surface contrast (actual rendered colors).
            spacing=page.add_style_tag(content="*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-bottom:2em!important}")
            assert page.evaluate("""()=>[...document.querySelectorAll('.tile,.tile-header,.open-card,.card-meta,.tile-description,.chip,.browse-btn')].every(e=>e.scrollWidth<=e.clientWidth+1)""")
            page.locator('.tile[data-id="social-1"] .open-card').click()
            assert page.locator("#detailInner").evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
            assert page.locator("#detailBody").evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
            page.screenshot(path=str(evidence/f"{engine.name}-320-text-spacing.png"))
            page.keyboard.press("Escape")
            spacing.evaluate("(e)=>e.remove()")
            for theme in ("dark","light"):
                page.evaluate("(theme)=>applyTheme(theme)",theme)
                for cat in ("ritual","leadership","safeguard","movement","social"):
                    page.locator(f'[data-cat="{cat}"]').click()
                    for selector,ratio in page.evaluate(contrast_check,[".tile .open-card",".tile .card-meta",".tile-description",".tile .favbtn"]):
                        assert ratio>=4.5,(selector,cat,theme,ratio)
                    page.locator(".tile .open-card").first.click()
                    for selector,ratio in page.evaluate(contrast_check,["#detailTitle","#detailMeta","#detailContent","#dockLabel","#detailFav","#dockClose"]):
                        assert ratio>=4.5,(selector,cat,theme,ratio)
                    page.keyboard.press("Escape")
            page.locator('[data-cat="all"]').click()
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
