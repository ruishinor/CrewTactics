# CrewTactics

A civilian quick-reference deck for teams training together. Browse 85 practical cards: Ritual, Leadership, Safeguard, Movement and Social. Search, filter, open a random card and save favorites locally. Social participation is voluntary.

## Run

Open `site/index.html` from an extracted checkout in a browser with JavaScript enabled, or run:

```sh
python -m http.server 8000 --directory site
```

No backend, account, external runtime dependency or network service is required for a local copy.

## Build and check

```sh
python tests/integrity.py
node --check site/app.js
python scripts/build.py
python -m http.server 8000 --directory dist
```

The build produces a static website in `dist/`, `dist/crew-tactics.html` (portable, single-file offline edition), and `dist/print.html` (one original card per A4 page). A secure hosted context or localhost can install the versioned offline cache; the downloaded file needs no service worker. Optional browser checks: install Playwright 1.57.0 for Python and Chromium/WebKit, then run `python tests/smoke.py`. Actual device validation is separate.

Start with [AGENTS.md](AGENTS.md) and [the checkpoint](docs/checkpoint.md). Card data lives in `site/cards.js`, artwork in `site/assets/`, retired variants and legacy Ritual images in `content/`. No deployment is authorized. Original artwork is owner-supplied; no third-party distribution license is asserted.
