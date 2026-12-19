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

| Layer | Role |
| --- | --- |
| **Atoms** | Smallest UI units |
| **Molecules** | Combinations of atoms |
| **Organisms** | Distinct interface sections |
| **Templates** | Civic page frames: site shell, forms, check answers, confirmation, notices |
| **Pages** | Civic instances: home, services, start, review, receipt, legal, and error pages |

Engine-only (not explorer pages): layout primitives, S0–S10 studio pipeline, per-project S7 specimens, technique library / catalogue seeds / tools. Consent keeps a deep-link demo for Components → chrome.

Source: `catalog.json` → `ia`, `groups`, `layer_groups`.
