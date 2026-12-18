# Kit components (atomic design → Carbon depth)

Layout lives in `engine/primitives/`. **UI components** live here.

| Layer | Role | Examples |
| --- | --- | --- |
| **Atoms** | Smallest UI units | button, toggle, tag, text-input, tooltip |
| **Molecules** | Combinations of atoms | form-field, tabs, accordion, notification |
| **Organisms** | Page sections / shell | form, modal, data-table, UI shell |
| **Templates** | Page-level layouts | app shell, dashboard, auth, marketing hero |
| **Pages** | Template instances | home, sign-in, settings, 404 |

## Explorer path (end goal)

```
Controls → Components → Compliance
```

Layout primitives stay in `engine/primitives/` (not on the rail). Components subnav: **Overview / Atoms / Molecules / Organisms / Templates / Pages**. See [`ia.md`](ia.md).

## Build order

1. Foundations / actions  
2. Form controls  
3. Feedback / overlays  
4. Navigation / disclosure  
5. Data display  
6. Shell  
7. Templates  
8. Pages  

## Tokens

Components use `build.py` CSS variables from each project’s `tokens.json`. WCAG **AA vs AAA** is a brief control (`brief.json` → `wcag`).

`build.py` appends `components/components.css` into each project’s `site.css` after layout primitives, so kit components are available in built pages.

## vs primitives vs project partials

- **Primitives** — layout only  
- **Kit components** — reusable Carbon-aligned UI through pages  
- **Project partials** — signatures at S6–S8; S7 specimen shows kit + partials  

Consent stays in `engine/primitives/consent.*` and is listed under Organisms → chrome.
