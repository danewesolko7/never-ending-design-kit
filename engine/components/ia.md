# Component information architecture

Explorer path for the living catalog (end goal):

```
Controls → Primitives → Components → Specimen → Compliance → Pipeline → References
```

Components rail (atomic design only):

```
Components
├── Overview
├── Atoms        → actions, form controls, status, content, feedback
├── Molecules    → form patterns, navigation, disclosure, feedback, data
└── Organisms    → forms, overlays, data, chrome & shell
```

Not separate Components layers (avoid link-farm “Templates/Pages”):
- **Layout templates** → Primitives + Specimen
- **Built pages** → Pipeline + Catalogue (under References)
- **Consent** → Organisms / chrome (full demo still at `/consent.html` via References)

Source: `catalog.json` → `ia`, `groups`, `layer_groups`. Alias entries (`alias_of`) stay in the catalog but are omitted from layer demos.
