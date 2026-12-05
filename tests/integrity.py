from pathlib import Path
from collections import Counter
import json, hashlib

site = Path(__file__).resolve().parents[1] / "site"
cards = json.JSONDecoder().raw_decode((site / "cards.js").read_text().split("=",1)[1].lstrip())[0]
ids = {c["id"] for c in cards}
assert len(ids) == len(cards) == 82
assert Counter(c["catKey"] for c in cards) == {"ritual":10,"leadership":17,"safeguard":16,"movement":15,"social":24}
for c in cards:
    assert c["id"] == f"{c['catKey']}-{c['number']}"
    assert all(r["id"] in ids for r in c["related"])
    b = (site / c["image"]).read_bytes()
    assert b
    assert c["image"].endswith(".svg") or (b[:4] == b"RIFF" and b[8:12] == b"WEBP")
assets = sorted((site / "assets").iterdir())
assert len(assets) == 82
h = 2166136261
for p in assets:
    b = p.read_bytes()
    digest = hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()
    for ch in f"site/assets/{p.name}:{digest}\n":
        h = ((h ^ ord(ch)) * 16777619) & 0xffffffff
assert h == 0x1e1d9e1c, f"Unexpected artwork fingerprint {h:08x}"
print("PASS: 82 IDs, category counts, related links, assets and recovered artwork fingerprint")
