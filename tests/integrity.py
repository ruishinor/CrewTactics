from pathlib import Path
from collections import Counter
import hashlib, json, re
from xml.etree import ElementTree
root = Path(__file__).resolve().parents[1]
site = root / "site"
source = (site / "cards.js").read_text(encoding="utf-8")
decoder = json.JSONDecoder()
cards = decoder.raw_decode(source.split("=",1)[1].lstrip())[0]
aliases = decoder.raw_decode(source.split("const CARD_ALIASES =",1)[1].lstrip())[0]
ids = {c["id"] for c in cards}
assert len(ids) == len(cards) == 85
assert Counter(c["catKey"] for c in cards) == {"ritual":11,"leadership":25,"safeguard":16,"movement":15,"social":18}
assert aliases == json.loads((root/"content/card-aliases.json").read_text())
retired = json.loads((root/"content/retired-cards.json").read_text())
assert {c["id"] for c in retired} == {k for k in aliases if k.startswith("social-")}
assert all(k not in ids and v in ids for k,v in aliases.items())
assert len({c["image"] for c in cards}) == 85
by_id = {c["id"]:c for c in cards}
for c in cards:
    assert c["id"] == f"{c['catKey']}-{c['number']}"
    assert c["title"] and c["duration"] and c["preview"]
    assert c.get("transcript"), c["id"]
    for heading in ("Introduction", "When to use", "Steps", "Tips", "Origin"):
        assert re.search(r"^"+heading+r"(?::.*)?$", c["transcript"], re.M|re.I), (c["id"], heading)
    refs = [r["id"] for r in c["related"]]
    assert len(refs) == len(set(refs)) and c["id"] not in refs
    assert all(r["id"] in ids and by_id[r["id"]]["title"] == r["title"] and by_id[r["id"]]["number"] == r["number"] for r in c["related"])
    p = site / c["image"]
    assert p.is_file() and p.stat().st_size
    if p.suffix == ".svg":
        assert ElementTree.parse(p).getroot().tag.endswith("svg")
    else:
        b = p.read_bytes()
        assert b[:4] == b"RIFF" and b[8:12] == b"WEBP"
for n in (4,5):
    b = (root/f"content/archive/legacy-ritual-{n}.webp").read_bytes()
    assert b[:4] == b"RIFF" and b[8:12] == b"WEBP"
limits = {"ritual":10,"leadership":17,"safeguard":16,"movement":15,"social":24}
original = []
for p in (site/"assets").iterdir():
    match = re.fullmatch(r"([a-z]+)-(\d+)\.(svg|webp)",p.name)
    if match and int(match[2]) <= limits[match[1]]: original.append(p)
assert len(original) == 82
h = 2166136261
for p in sorted(original):
    b = p.read_bytes()
    digest = hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()
    for ch in f"site/assets/{p.name}:{digest}\n": h = ((h ^ ord(ch))*16777619)&0xffffffff
assert h == 0x1e1d9e1c, f"Original artwork fingerprint changed: {h:08x}"
assert all(c.get("transcript") for c in cards if c["id"] in {"ritual-11","safeguard-2"} or c["catKey"] == "leadership" and c["number"] >= 18)
assert len({c["print"]["id"] for c in cards}) == 85
for c in cards:
    p=c["print"]
    assert p["hook"] and p["contexts"] and p["steps"] and p["tips"] and p["source"]
    assert all(x["label"] and x["text"] for x in p["contexts"])
    assert all(isinstance(x,str) and x.strip() for x in p["steps"]+p["tips"])
    if c["catKey"] == "social": assert any("passing is allowed" in x.lower() for x in p["tips"])
assert any("informing the rest of the group" in x for x in by_id["safeguard-7"]["print"]["tips"])
assert any("does not make the next section safer" in x for x in by_id["safeguard-12"]["print"]["tips"])
assert any("guide them to the group" in x for x in by_id["safeguard-16"]["print"]["tips"])
print("PASS: 85 active IDs and native content sections, print instructions, original artwork, archives, aliases, references, generated SVGs")
