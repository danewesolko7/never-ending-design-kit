# Kit components (atomic design)

Layout lives in `engine/primitives/`. **UI components** live here, modelled on atomic design toward a Carbon-like catalog the explorer can browse and customize.

| Layer | Role | Examples |
| --- | --- | --- |
| **Atoms** | Smallest UI units; no nested components | button, link, text-input, label, badge |
| **Molecules** | Simple combinations of atoms | form-field, search-field, button-group |
| **Organisms** | Distinct sections of a page | page-header, site-nav, consent banner |

## Tokens

Components paint with the same CSS variables `build.py` emits from each project’s `tokens.json`:

- Colour: `--c-paper`, `--c-ink`, `--c-ink-2`, `--c-tint`, `--c-accent`, `--c-focus`
- Space / radius: `--s-1`…, `--r-1`…
- Type roles: `h1`/`h2`/`h3`, `.k-body`, `.k-lede`

Explorer demos map chrome vars onto those names so components preview without a full project build. WCAG **AA vs AAA** is a project brief control (`brief.json` → `wcag`); components aim for AA with fixture tokens and tighten with AAA briefs via Controls.

## vs primitives vs project partials

- **Primitives** — layout only (stack, grid, cover…). No colour or type.
- **Kit components** — reusable UI atoms/molecules/organisms, token-styled, catalogued in `catalog.json`.
- **Project partials** (`partials/`) — signature pieces invented per project at S6–S8; S7’s specimen plate shows kit components **plus** those partials.

Consent stays in `engine/primitives/consent.*` (injected by `build.py`) and is listed here as an organism so the catalog is complete.
