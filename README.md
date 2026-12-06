# CrewTactics

A civilian quick-reference deck for teams training together. Browse 85 practical cards in Ritual, Leadership, Safeguard, Movement and Social. Search, filter, open a random card and save favorites locally. Social participation is voluntary.

## Run
Open `site/index.html` in an extracted checkout, or serve it with `python -m http.server 8000 --directory site`. No backend, account or external runtime dependency is required.

## Build and verify
```sh
python tests/integrity.py
node --check site/app.js
python scripts/build.py
python -m http.server 8000 --directory dist
```

Build outputs: static website; `crew-tactics.html` single-file offline copy; `print.html` interleaved 76 × 126 mm card sides; `print-fronts.html` and `print-backs.html`; `print-reference.html` A4 full artwork. Hosted caching requires a secure context or localhost and an initial successful installation. The downloaded file requires no service worker. Optional browser qualification: install Playwright 1.57.0 with Chromium and WebKit, run `python tests/smoke.py` and `python tests/print_check.py` (renders PDF editions into dist). CI artifacts are candidates, not deployment. Physical print and device checks are separate.

Start with [AGENTS.md](AGENTS.md) and [the checkpoint](docs/checkpoint.md). Native digital card text, source provenance and separate practical print instructions live in `site/cards.js`; artwork in `site/assets/`; retired variants in `content/`. See [content reconciliation](docs/decisions/content-reconciliation.md) and [print master decision](docs/decisions/print-masters.md). No production promotion is authorized; preview is gated by source and visual review. Original artwork is owner-supplied; no third-party distribution license is asserted.
