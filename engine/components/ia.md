# Component information architecture

Atomic design layers for the kit explorer. Components are browsed **by layer**, then **by group**.

```
Components
├── Overview          → /components.html
├── Atoms             → /components-atoms.html
│   ├── Actions
│   ├── Form controls
│   ├── Status & labels
│   ├── Content
│   └── Feedback
├── Molecules         → /components-molecules.html
│   ├── Form patterns
│   ├── Navigation
│   ├── Disclosure
│   ├── Feedback
│   └── Data display
├── Organisms         → /components-organisms.html
│   ├── Forms
│   ├── Overlays
│   ├── Data
│   └── Chrome & shell
├── Templates         → /components-templates.html  (primitives + specimen)
└── Pages             → /components-pages.html      (catalogue + pipeline)
```

Layout primitives stay under **Primitives** (not coloured UI). Project signatures stay in `partials/` and appear on the S7 specimen.

Source of truth: `catalog.json` → `ia`, `groups`, `layer_groups`, and each component’s `group`.
