# Stylematic

Agent SDK host for the [never-ending design kit](../README.md). Turns the
2016 [automated front-end style guide](https://danewesolko.medium.com/automated-front-end-style-guide-design-328e888557da)
idea into a runnable studio: stages, craft checks, and human creative-director
gates, wrapping `bin/studio`. Focused skills cover S0 (`project-brief`),
S1–S2 (`research-content`), S3–S4 (`structure-direction`), S5–S6
(`copy-comps`), S7 living style guide (`design-system-specimen` —
specimen in `out/site/`, `DESIGN.md` via `designmd`), and S8
(`production`). Explorer catalog changes load `visual-design` and the
`visual-designer` subagent, and `information-architecture` and the
`information-architect` subagent. Kit cleanup, explorer implementation, and
open-source readiness load `kit-engineering`, `explorer-engineering`, and
`release-readiness`. `brief.json` `"wcag": "AA"|"AAA"` (default AAA) is read by
`pass` / `comply`.

## Local

```bash
cd stylematic
npm install
npx --yes "@grok/agent-sdk@0.8.3" validate --dir .
npx --yes "@grok/agent-sdk@0.8.3" tool call studio_paths --dir . --input '{}'
npx --yes "@grok/agent-sdk@0.8.3" dev
```

### First-run setup (required once per machine)

`studio_status` and `studio_start` with `checkOnly` use `--no-setup`, so they
fail on a fresh checkout until the shared cache has axe-core and playwright.

From the **kit checkout root** (parent of `stylematic/`):

```bash
export KIT_HOME="$PWD"
bash engine/tools/setup.sh
```

Or from Stylematic (wraps the same `studio tool setup`):

```bash
cd stylematic
npx --yes "@grok/agent-sdk@0.8.3" tool call studio_setup --dir . --input '{}'
npx --yes "@grok/agent-sdk@0.8.3" tool call studio_setup --dir . --input '{"checkOnly":true}'
```

After setup, paths / status / start `--check` succeed. Cache lives in
`$KIT_CACHE` (default `~/.cache/design-kit`); `KIT_HOME/.node` points at it.

`KIT_HOME` / `STYLEMATIC_KIT_ROOT` default to the kit checkout (parent of this
folder). See `../engine/adapters/agent-sdk.md`.
