---
name: studio
description: Drive a never-ending design kit project with bin/studio (start, gate, tools, explore). Use when building or advancing a gated studio project.
---

# Studio

Product path: kit explorer + `bin/studio` on your machine (set `KIT_HOME` to the workspace that holds `studio/` and `projects/`).

- New / resume: `bin/studio start <project>` (runs setup as needed, prints stage and status).
- Gate: `bin/studio gate --ready | --decide … | --status | --checklist | --reopen … | --retro`.
- Tools: `bin/studio tool <name> …` (`pass`, `build`, `comply`, `refs`, `uniq`, …).
- Explore: `bin/studio explore` (Controls → Components → Compliance).
- Paths: `bin/studio paths`.

Stage prompts: `engine/prompts/S0.md`–`S10.md`. Role write-ups: `agents/`. Do not invent CD gate decisions.
