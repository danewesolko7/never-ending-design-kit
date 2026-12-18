# Kit explorer

Living catalog for the never-ending design kit (static HTML, no React/Storybook).

**Primary rail:** Controls → Components → Compliance

Layout primitives stay in `engine/primitives/` (not on the rail).

- **Components** subnav: Overview / Atoms / Molecules / Organisms / Templates / Pages (`engine/components/`)

```bash
python3 engine/tools/explorer.py --build
studio explore
```

Studio stages, project specimens, and technique/catalogue refs stay in the engine — not explorer pages.
