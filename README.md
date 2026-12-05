# CrewTactics

A civilian quick-reference deck for teams training together. Browse practical rituals, leadership, safety, movement and social cards; search, filter, open a random card and save favorites locally.

## Run

Open `site/index.html` from an extracted checkout in a browser with JavaScript enabled, or run:

```sh
python -m http.server 8000 --directory site
```

Open http://localhost:8000. No backend, account, external runtime dependency or network service is required to use a local copy.

## Develop

Start with [AGENTS.md](AGENTS.md) and [the checkpoint](docs/checkpoint.md). The recovered card inventory is in `site/cards.js`, artwork in `site/assets/`, presentation in `site/index.html` and `site/styles.css`, interactions in `site/app.js`. Run `python tests/integrity.py` and `node --check site/app.js` before changes. Browser and offline qualification are separate from static checks.

No deployment is authorized by this repository recovery. Original card artwork is owner-supplied; no third-party distribution license is asserted.
