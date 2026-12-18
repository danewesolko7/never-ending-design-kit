# Kit explorer

Static catalog of never-ending design kit pieces: layout primitives, an atomic
components catalog (`engine/components/` — atoms → molecules → organisms), a
sample S7 specimen / design-system plate (from `fixtures/sample/`), compliance
jurisdictions (markets, consent modes, laws), the starter technique library,
catalogue seeds, stages/agents and tools.

Regenerate from sources (always before commit when `library.md`,
`catalogue.json`, or the sample fixture tokens/specimen change):

```bash
python3 engine/tools/explorer.py --build
studio explore
```

Project living style guides still build per project at S7
(`out/site/specimen.html`). The explorer’s specimen plate is a static demo of
that shape, using the sample fixture — not a substitute for a project build.
