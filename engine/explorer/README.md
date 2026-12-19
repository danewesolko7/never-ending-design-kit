# Kit explorer

Living catalog for the never-ending design kit (static HTML, no React/Storybook).

**Primary rail:** Controls, with Compliance under it, then Components

Layout primitives stay in `engine/primitives/` (not on the rail).

- **Controls** — civic brief builder at `controls.html`. Presets, markets, WCAG AA or AAA, and colors stay on one page. Export unlocks when at least one market is selected and the contrast pairs pass.

- **Components** — a landing page at `components.html`, plus one page per component under `components/`. The landing page introduces the catalog. The side menu is the list of every component.
- Each Components page includes the full component menu. Atoms, Molecules, Organisms, Templates, and Pages start open. The current component is marked, and its group starts open.
- Layer names, group names, and component names use different size, weight, and indent so the three levels are distinct.
- Without JavaScript, that menu still lists every component. Find a component is hidden in that case, because filtering needs the browser.
- With JavaScript, Find a component stays visible while the menu scrolls.

```bash
python3 engine/tools/explorer.py --build
studio explore
```

Studio stages, project specimens, and technique/catalogue refs stay in the engine — not explorer pages.
