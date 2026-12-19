# Kit explorer

Living catalog for the never-ending design kit (static HTML, no React/Storybook).

**Primary rail:** Controls → Components → Compliance

Layout primitives stay in `engine/primitives/` (not on the rail).

- **Components** — a landing page at `components.html`, plus one page per component under `components/`. The landing page introduces the catalog. The side menu is the list of every component.
- Each Components page includes the full component menu, with the current component marked and its layer and group open.
- Without JavaScript, that menu still lists every component. Find a component is hidden in that case, because filtering needs the browser.
- With JavaScript, Find a component stays visible while the menu scrolls.

```bash
python3 engine/tools/explorer.py --build
studio explore
```

Studio stages, project specimens, and technique/catalogue refs stay in the engine — not explorer pages.
