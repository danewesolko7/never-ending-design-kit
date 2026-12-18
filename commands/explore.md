---
description: Build and open the kit explorer (primitives, tokens, jurisdictions, library, stages) in a browser.
argument-hint: [--port N]
---

Open the never-ending design kit explorer for the creative director.

1. Run `studio explore $ARGUMENTS` (default port 8765). It regenerates `engine/explorer/` from
   `library.md`, `catalogue.json`, fixture tokens, consent primitives and
   `ref/compliance/jurisdictions.json`, then serves the catalog.
2. Tell the CD the URL it printed (`http://127.0.0.1:<port>/`).
3. Do not start a project or change gates. This is kit browsing only; project specimens still build at S7.
