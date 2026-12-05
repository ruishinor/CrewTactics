"""Validate physical card layout and render reviewable PDF artifacts."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(root/"dist")))
Thread(target=server.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={"width":900,"height":1100})
        page.emulate_media(media="print")
        for name,count in (("print",170),("print-fronts",85),("print-backs",85)):
            page.goto(f"http://127.0.0.1:{server.server_port}/{name}.html")
            expect(page.locator(".paper-card")).to_have_count(count)
            overflow=page.locator(".paper-card").evaluate_all("""cards=>cards.filter(c=>c.scrollHeight>c.clientHeight+1||c.scrollWidth>c.clientWidth+1).map(c=>({id:c.dataset.card,side:c.className,scroll:c.scrollHeight,height:c.clientHeight}))""")
            assert not overflow, f"Print card overflow: {overflow}"
            pdf=page.pdf(path=str(root/"dist"/(name+".pdf")),prefer_css_page_size=True,print_background=True)
            assert pdf.startswith(b"%PDF")
            print(f"PASS: {name}, {count} laid-out card sides, PDF rendered")
        browser.close()
finally:
    server.shutdown()
