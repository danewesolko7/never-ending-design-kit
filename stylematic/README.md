# Stylematic

Agent SDK host for the [never-ending design kit](../README.md). Turns the
2016 [automated front-end style guide](https://danewesolko.medium.com/automated-front-end-style-guide-design-328e888557da)
idea into a runnable studio: stages, craft checks, and human creative-director
gates, wrapping `bin/studio`.

## Local

```bash
cd stylematic
npm install
npx --yes "@grok/agent-sdk@0.8.3" validate --dir .
npx --yes "@grok/agent-sdk@0.8.3" tool call studio_paths --dir . --input '{}'
npx --yes "@grok/agent-sdk@0.8.3" dev
```

`KIT_HOME` / `STYLEMATIC_KIT_ROOT` default to the kit checkout (parent of this
folder). See `../engine/adapters/agent-sdk.md`.
