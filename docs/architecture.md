# Architecture and knowledge authority

Dependency-free HTML/CSS/JavaScript, with a Python standard-library build. Canonical active inventory in site/cards.js; artwork in site/assets; original retired data and Ritual artwork in content. Permanent identifiers remain stable; aliases redirect directly to active identities, including prior browser favorites. Related references resolve to active IDs. Category counts derive from active data. Original raster artwork contains historical UI chrome, so its baked category totals are not authoritative; the live app shows active counts and positions. Full text exists for SVG cards, new/revised cards and six visually transcribed Social cards; other raster previews remain explicitly partial.

Local storage holds only favorites, theme and view preferences; corrupt or denied storage must not prevent use. No accounts, backend, trackers or external calls. Dialogs isolate background interaction and support keyboard focus return.

scripts/build.py produces dist/index.html, active images, portable crew-tactics.html and print.html. A generated service worker installs an exact SHA-256 manifest into a versioned cache; install failures discard the incomplete generation. Activation waits for normal browser lifecycle and removes obsolete caches only for its scope. Cache misses for known files return a failure rather than mix generations. A first visit requires connectivity; storage eviction and physical-device behavior need qualification. The portable file remains a no-service-worker fallback.

Scope and accepted decisions on main define intent. Code and tests establish implementation; deployment is separate. The original compiled deck and prior 40-card source are evidence, not alternative live inventories. No Vercel deployment.
