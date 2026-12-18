---
description: Build and open the kit explorer (Controls → Components → Compliance) in a browser.
argument-hint: [--port N]
---

Open the never-ending design kit explorer for the creative director.

1. Run `studio explore $ARGUMENTS` (default port 8765). It regenerates `engine/explorer/` from
   components and compliance data, then serves the catalog.
2. Tell the CD the URL it printed (`http://127.0.0.1:<port>/`).
3. Primary path: Controls → Components → Compliance (civic presets and AA/AAA on Controls;
   atomic components; jurisdiction rules). Layout primitives stay in `engine/primitives/` only.
4. Do not start a project or change gates. This is kit browsing only.
