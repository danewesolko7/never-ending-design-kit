# Kit components (atomic design → Carbon depth)

Layout lives in `engine/primitives/`. **UI components** live here, modelled on atomic design and aligned to the [Carbon Design System](https://www.carbondesignsystem.com/) core set.

| Layer | Role | Examples |
| --- | --- | --- |
| **Atoms** | Smallest UI units | button, toggle, tag, text-input, tooltip |
| **Molecules** | Combinations of atoms | form-field, tabs, accordion, notification |
| **Organisms** | Page sections / shell | form, modal, data-table, UI shell |

## Build order (logical)

1. **Foundations / actions** — button, link, tag, list, code snippet, loading  
2. **Form controls** — inputs, checkbox/radio, toggle, select, slider, date, dropdown, multiselect, file, form  
3. **Feedback / overlays** — notification, tooltip, toggletip, popover, modal, progress  
4. **Navigation / disclosure** — breadcrumb, tabs, content switcher, accordion, pagination, menus  
5. **Data display** — tile, contained/structured list, data table, tree view  
6. **Shell** — page header, site nav, UI shell header / left / right / composed  

`catalog.json` lists every entry with optional `carbon` mapping and `_coverage` against Carbon core targets.

## Tokens

Components paint with the same CSS variables `build.py` emits from each project’s `tokens.json` (`--c-*`, `--s-*`, `--r-*`). Explorer demos map chrome vars onto those names. WCAG **AA vs AAA** is a project brief control (`brief.json` → `wcag`).

## vs primitives vs project partials

- **Primitives** — layout only (stack, grid, cover…).  
- **Kit components** — reusable Carbon-aligned UI, catalogued here.  
- **Project partials** — signature pieces at S6–S8; S7 specimen shows kit components **plus** those partials.

Consent stays in `engine/primitives/consent.*` and is listed as an organism so the catalog stays complete.

## Information architecture

See [`ia.md`](ia.md). Explorer rail nests **Overview / Atoms / Molecules / Organisms / Templates / Pages** under Components; each layer page groups components by role.
