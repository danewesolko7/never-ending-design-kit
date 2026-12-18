# Kit explorer

Living catalog for the never-ending design kit (static HTML, no React/Storybook).

**Primary rail:** Controls → Primitives → Components → Compliance → References

- **Components** subnav: Overview / Atoms / Molecules / Organisms (`engine/components/`)
- **References** holds technique library, catalogue seeds, tools, fixture tokens sheet, consent demo

```bash
python3 engine/tools/explorer.py --build
studio explore
```

Studio stages (S0–S10) and project specimens stay in the engine / per-project builds — not explorer pages.
