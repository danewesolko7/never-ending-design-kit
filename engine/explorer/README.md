# Kit explorer

Static catalog of never-ending design kit pieces: layout primitives, the starter
technique library, catalogue seeds, stages/agents and tools.

Regenerate from sources (always before commit when `library.md` or
`catalogue.json` change):

```bash
python3 engine/tools/explorer.py --build
studio explore
```

Project living style guides still build per project at S7
(`out/site/specimen.html`). This explorer is for the kit itself.
