# Component information architecture

Explorer path for the living catalog:

```
Controls → Primitives → Components → Compliance → References
```

Components rail (atomic design only):

```
Components
├── Overview
├── Atoms        → actions, form controls, status, content, feedback
├── Molecules    → form patterns, navigation, disclosure, feedback, data
└── Organisms    → forms, overlays, data, chrome & shell
```

Not explorer surfaces:
- **S0–S10 pipeline** — studio stages and CD gates live in `engine/prompts/` / `bin/studio`, not the catalog UI
- **S7 project specimen** — per-project build only
- **Consent** — organism under chrome; full demo via References
- Technique library / catalogue / tools / tokens — References

Source: `catalog.json` → `ia`, `groups`, `layer_groups`. Alias entries (`alias_of`) stay in the catalog but are omitted from layer demos.
