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
def print_editions(cards):
    """Produce the established 76 x 126 mm physical format, without screenshot UI chrome."""
    esc = html.escape
    css = """*{box-sizing:border-box}body{margin:0;background:#e8edf0;font-family:Arial,Helvetica,sans-serif;color:#182632}nav{padding:12px;text-align:center}nav a{margin:0 8px;color:#183e60}.paper-card{width:76mm;height:126mm;padding:6mm;display:flex;flex-direction:column;gap:1.5mm;margin:4mm auto;background:#eef3f5;break-after:page;border:1px solid #aab7be;print-color-adjust:exact;-webkit-print-color-adjust:exact}.paper-card:last-of-type{break-after:auto}.front{background:var(--color);color:#fff}.card-head{display:flex;justify-content:space-between;align-items:baseline;font-size:8pt;font-weight:bold;gap:2mm}.card-head span:last-child{text-align:right}.paper-card h2{margin:0;font-size:11.5pt;line-height:1.1;border-bottom:1px solid currentColor;padding-bottom:1.2mm}.front h2{font-size:17pt;line-height:1.15;padding-bottom:3mm;margin:2mm 0}.hook{font-size:13pt;font-weight:bold;line-height:1.2;margin:3mm 0 1mm}.context{font-size:9pt;line-height:1.2;margin:0}.context b{display:block;font-size:8pt;margin-bottom:.5mm}.back{font-size:8.4pt;line-height:1.15}.back h3{font-size:9pt;margin:0;color:var(--color);letter-spacing:.025em}.back ol,.back ul{margin:0;padding-left:4mm}.back li{margin:0 0 .7mm;break-inside:avoid}.back .card-head{color:var(--color)}.paper-card footer{margin-top:auto;text-align:center;font-size:7pt;font-weight:bold;letter-spacing:.1em}.back footer{color:var(--color)}@page{size:76mm 126mm;margin:0}@media print{body{background:white}nav{display:none}.paper-card{margin:0;border:0}}"""
    front, back = [], []
    for c in cards:
        p=c["print"]
        ident=esc(p["id"])
        title=esc(c["title"])
        meta=esc(c["category"]+(" · "+c["subtype"].title() if c["subtype"] else "")+" · "+c["duration"])
        color=esc(c["color"],quote=True)
        head=f'<div class="card-head"><span>{ident}</span><span>{meta}</span></div><h2>{title}</h2>'
        context="".join(f'<p class="context"><b>{esc(x["label"])}</b>{esc(x["text"])}</p>' for x in p["contexts"])
        steps="".join(f'<li>{esc(x)}</li>' for x in p["steps"])
        tips="".join(f'<li>{esc(x)}</li>' for x in p["tips"])
        front.append(f'<article class="paper-card front" data-card="{ident}" style="--color:{color}">{head}<p class="hook">{esc(p["hook"])}</p>{context}<footer>CREWTACTICS</footer></article>')
        back.append(f'<article class="paper-card back" data-card="{ident}" style="--color:{color}">{head}<h3>HOW TO USE</h3><ol>{steps}</ol><h3>TIPS</h3><ul>{tips}</ul><footer>CREWTACTICS</footer></article>')
    nav='<nav aria-label="Print editions"><a href="print.html">Interleaved</a><a href="print-fronts.html">Fronts</a><a href="print-backs.html">Backs</a><a href="print-reference.html">Source artwork reference (A4)</a></nav>'
    for name, pages in (("print.html",[page for pair in zip(front,back) for page in pair]),("print-fronts.html",front),("print-backs.html",back)):
        write(DIST/name,'<!doctype html><html lang="en"><meta charset="utf-8"><title>CrewTactics print cards</title><style>'+css+'</style><body>'+nav+"".join(pages)+'</body></html>')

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
    write(DIST / "print-reference.html", print_page)
    print_editions(cards)
    hosted = source.replace('<html lang="en">', '<html lang="en" data-offline="true">').replace('<h3>Information</h3>', '<h3>Offline and print</h3><p id="offlineStatus" aria-live="polite">Preparing offline copy…</p><p><a href="crew-tactics.html" download>Download offline HTML</a> · <a href="print.html">Print cards</a></p><h3>Information</h3>')
    write(DIST / "index.html", hosted)
    paths = ["index.html", "styles.css", "cards.js", "app.js", "print.html", "print-fronts.html", "print-backs.html", "print-reference.html"] + sorted({c["image"] for c in cards})
    manifest = {name: hashlib.sha256((DIST / name).read_bytes()).hexdigest() for name in paths}
    worker = (ROOT / "scripts" / "sw-template.js").read_text(encoding="utf-8")
    version = hashlib.sha256((json.dumps(manifest, sort_keys=True) + worker).encode()).hexdigest()
    worker = worker.replace("__MANIFEST__", json.dumps(manifest, ensure_ascii=False)).replace("__VERSION__", json.dumps(version))
    write(DIST / "sw.js", worker)
    print(f"Built {len(cards)} active cards, {len(paths)} cached files, portable HTML and print edition. Generation {version[:12]}")
if __name__ == "__main__":
    main()
