# Component information architecture

Explorer path for the living catalog:

```
Controls → Primitives → Components → Compliance → Pipeline → References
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
- **S7 project specimen** — still built per project at Systems (`out/site/specimen.html`); not duplicated in the kit explorer
- **Consent** — organism under chrome; full demo via References
- Technique library / catalogue / tools / tokens — References

Source: `catalog.json` → `ia`, `groups`, `layer_groups`. Alias entries (`alias_of`) stay in the catalog but are omitted from layer demos.
