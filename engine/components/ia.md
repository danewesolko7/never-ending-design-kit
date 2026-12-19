# Component information architecture

Explorer path for the living catalog:

```
Controls → Components → Compliance
```

Layout primitives stay in `engine/primitives/` (not on the explorer rail).

Components rail (full atomic design):

```
Components
├── Overview
├── Atoms
├── Molecules
├── Organisms
├── Templates
└── Pages
```

| Layer | Groups |
| --- | --- |
| **Atoms** | Tokens, Actions, Form controls, Status & labels, Type & text, Media & identity, Feedback |
| **Molecules** | Form patterns, Action patterns, Navigation, Lists, Disclosure, Feedback, Data display |
| **Organisms** | Forms, Overlays, Tables, Cards, Data, Sections, Chrome & shell |
| **Templates** | Site frames, Staff frames, Service flows, Civic content |
| **Pages** | Civic pages, Service pages, Staff pages, Utility pages |

Each primary component sits in one group. On a wide screen, the rail keeps the layer links visible while a Components page scrolls. On a small screen, the layer links stay in a strip under the mobile bar. On a layer page, the groups on that layer stay visible across the full content column, and a group link moves to that group.

Placeholder demo links do not jump the explorer to the top. Links inside a specimen that point at a field in that same specimen, such as an error summary, still move to the field. The explorer skip link stays.

Engine-only (not explorer pages): layout primitives, S0–S10 studio pipeline, per-project S7 specimens, technique library / catalogue seeds / tools. Consent keeps a deep-link demo for Components → chrome.

Source: `catalog.json` → `ia`, `groups`, `layer_groups`. The information architect role is `agents/information-architect.md`.
