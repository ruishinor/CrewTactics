"""Build static, portable and print editions from the same active deck. No third-party runtime dependencies."""
import base64
import hashlib
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DIST = ROOT / "dist"
def inventory():
    source = (SITE / "cards.js").read_text(encoding="utf-8")
    decoder = json.JSONDecoder()
    cards = decoder.raw_decode(source.split("=", 1)[1].lstrip())[0]
    aliases = decoder.raw_decode(source.split("const CARD_ALIASES =", 1)[1].lstrip())[0]
    return cards, aliases
def js_data(cards, aliases):
    encode = lambda v: json.dumps(v, ensure_ascii=False).replace("<", "\\u003c")
    return "const CARDS = " + encode(cards) + ";\nconst CARD_ALIASES = " + encode(aliases) + ";"
def write(path, text):
    path.write_text(text, encoding="utf-8")
def main():
    cards, aliases = inventory()
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    for name in ("index.html", "styles.css", "cards.js", "app.js"):
        shutil.copyfile(SITE / name, DIST / name)
    for card in cards:
        src = SITE / card["image"]
        dest = DIST / card["image"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
    source = (SITE / "index.html").read_text(encoding="utf-8")
    css = (SITE / "styles.css").read_text(encoding="utf-8")
    app = (SITE / "app.js").read_text(encoding="utf-8")
    assert "</script" not in app.lower() and "</style" not in css.lower()
    inline = []
    for card in cards:
        path = SITE / card["image"]
        mime = "image/svg+xml" if path.suffix == ".svg" else "image/webp"
        inline.append(dict(card, image="data:" + mime + ";base64," + base64.b64encode(path.read_bytes()).decode("ascii")))
    portable = source.replace('<link rel="stylesheet" href="styles.css">', '<style>' + css + '</style>')
    portable = portable.replace('<script src="cards.js"></script>', '<script>' + js_data(inline, aliases) + '</script>')
    portable = portable.replace('<script src="app.js"></script>', '<script>' + app + '</script>')
    write(DIST / "crew-tactics.html", portable)
    pages = []
    for card in cards:
        title = html.escape(card["title"])
        asset = html.escape(card["image"], quote=True)
        ident = html.escape(card["id"])
        pages.append(f'<article><h2>{ident} — {title}</h2><img src="{asset}" alt="{title}"></article>')
    print_page = '<!doctype html><html lang="en"><meta charset="utf-8"><title>CrewTactics print deck</title><style>body{font-family:system-ui;text-align:center}article{break-after:page;margin:0 auto 2rem;max-width:190mm}h2{font-size:11pt;margin:0 0 2mm}img{width:auto;height:auto;max-width:100%;max-height:260mm;object-fit:contain}@page{size:A4;margin:8mm}@media print{body{margin:0}article{margin:0}article:last-child{break-after:auto}}</style><body>' + "".join(pages) + '</body></html>'
    write(DIST / "print.html", print_page)
    hosted = source.replace('<html lang="en">', '<html lang="en" data-offline="true">').replace('<h3>Information</h3>', '<h3>Offline and print</h3><p id="offlineStatus" aria-live="polite">Preparing offline copy…</p><p><a href="crew-tactics.html" download>Download offline HTML</a> · <a href="print.html">Print deck</a></p><h3>Information</h3>')
    write(DIST / "index.html", hosted)
    paths = ["index.html", "styles.css", "cards.js", "app.js", "print.html"] + sorted({c["image"] for c in cards})
    manifest = {name: hashlib.sha256((DIST / name).read_bytes()).hexdigest() for name in paths}
    worker = (ROOT / "scripts" / "sw-template.js").read_text(encoding="utf-8")
    version = hashlib.sha256((json.dumps(manifest, sort_keys=True) + worker).encode()).hexdigest()
    worker = worker.replace("__MANIFEST__", json.dumps(manifest, ensure_ascii=False)).replace("__VERSION__", json.dumps(version))
    write(DIST / "sw.js", worker)
    print(f"Built {len(cards)} active cards, {len(paths)} cached files, portable HTML and print edition. Generation {version[:12]}")
if __name__ == "__main__":
    main()
