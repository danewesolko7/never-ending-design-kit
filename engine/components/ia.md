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

Each primary component sits in one group and has its own explorer page. The Components overview is a landing page. The side navigation lists every component under Components, grouped by layer and group. Layer names group that list. They do not open a page of every component on the layer.

Placeholder demo links do not jump the explorer to the top. Links inside a specimen that point at a field in that same specimen, such as an error summary, still move to the field. The explorer skip link stays.

Engine-only (not explorer pages): layout primitives, S0–S10 studio pipeline, per-project S7 specimens, technique library / catalogue seeds / tools. Consent keeps a deep-link demo for Components → chrome.

Source: `catalog.json` → `ia`, `groups`, `layer_groups`. The information architect role is `agents/information-architect.md`.
