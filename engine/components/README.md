# Kit components (atomic design)

Layout lives in `engine/primitives/`. **UI components** live here.

| Layer | Role | Examples |
| --- | --- | --- |
| **Atoms** | Smallest UI units | button, toggle, tag, text-input, tooltip |
| **Molecules** | Combinations of atoms | form-field, tabs, accordion, lists, notification |
| **Organisms** | Page sections / shell | form, modal, data-table, card list, UI shell |
| **Templates** | Civic and staff frames | site shell, service detail, staff dashboard, notice |
| **Pages** | Template instances | civic home, services, staff records, 404 |

## Explorer path (end goal)

```
Controls, with Compliance under it, then Components
```

Layout primitives stay in `engine/primitives/` (not on the rail). Each component has its own explorer page. The side navigation lists every component under Components, grouped by layer and group. See [`ia.md`](ia.md).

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
- **Kit components** — reusable interface components through pages  
- **Project partials** — signatures at S6–S8; S7 specimen shows kit + partials  

Consent stays in `engine/primitives/consent.*` and is listed under Organisms → chrome.
