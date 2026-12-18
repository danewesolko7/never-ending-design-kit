# Kit explorer

Living catalog for the never-ending design kit (static HTML, no React/Storybook).

**Primary rail:** Controls → Primitives → Components → Specimen → Compliance → Pipeline → References

- **Components** subnav: Overview / Atoms / Molecules / Organisms (`engine/components/`)
- **References** holds technique library, catalogue seeds, tools, fixture tokens sheet, consent demo
- Specimen is the S7 plate shape from `fixtures/sample/`

```bash
python3 engine/tools/explorer.py --build
studio explore
```

Project living style guides still build per project at S7 (`out/site/specimen.html`).
