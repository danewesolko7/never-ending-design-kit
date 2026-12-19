# Kit explorer

Living catalog for the never-ending design kit (static HTML, no React/Storybook).

**Primary rail:** Controls → Components → Compliance

Layout primitives stay in `engine/primitives/` (not on the rail).

- **Components** — overview plus one page per component under `components/`.
- The component menu is the shared fragment `component-nav.html`. Each Components page loads it, then marks the current component.
- Without JavaScript, a Components page links back to the Components overview, which lists every component.
- Find a component stays visible while that menu scrolls.

```bash
python3 engine/tools/explorer.py --build
studio explore
```

Studio stages, project specimens, and technique/catalogue refs stay in the engine — not explorer pages.
