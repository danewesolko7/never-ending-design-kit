---
description: Build and open the kit explorer (controls, primitives, components, specimen, pipeline) in a browser.
argument-hint: [--port N]
---

Open the never-ending design kit explorer for the creative director.

1. Run `studio explore $ARGUMENTS` (default port 8765). It regenerates `engine/explorer/` from
   components, primitives, fixture specimen/tokens, compliance data, library and catalogue,
   then serves the catalog.
2. Tell the CD the URL it printed (`http://127.0.0.1:<port>/`).
3. Primary path: Controls → Primitives → Components → Specimen → Compliance → Pipeline.
   References holds library, catalogue, tools, tokens sheet and consent demo.
4. Do not start a project or change gates. This is kit browsing only; project specimens still build at S7.
