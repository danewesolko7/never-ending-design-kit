---
description: Use when starting or advancing a never-ending design kit project through the next stage up to a creative-director gate.
---

# Run a studio stage

1. Resolve the project name. If `studio_paths` reports `setupReady: false`,
   call `studio_setup` once, then continue.
2. Call `studio_start` (or `studio_status` if it may already be waiting on a
   gate).
3. If status says waiting for the creative director, show `out/packet.md`
   and stop. Do not decide.
4. Read the files `studio_start` lists, in order. Engine paths live under
   `engine/`; studio taste under `studio/`; project files under
   `projects/<name>/`.
5. Follow `engine/prompts/S<n>.md` within its LIMITS. Use `studio_run_tool`
   for pass, refs, uniq, build, milestone, policy, comply, seed, and the rest.
   Prefer focused skills when the stage has one:
   - **0** → `project-brief`
   - **1–2** → `research-content`
   - **3–4** → `structure-direction` (choice stages; stop for pick)
   - **5–6** → `copy-comps`
   - **7** → `design-system-specimen` (specimen / `pass --system` / `designmd`)
   - **8** → `production` (batches; copy then layout; `pass --all` / `comply`)
6. Honor `brief.json` `"wcag": "AA"|"AAA"` (default AAA). `pass` and
   `comply` read it — never invent a level.
7. Write the hand-off to `docs/stages/<n>.md` using
   `engine/prompts/templates.md` (HAND-OFF).
8. Call `studio_gate` with `action: "ready"`. At visual gates also run
   `action: "checklist"` and `studio_run_tool` milestone when the prompt
   requires it.
9. Show the CD the packet and every check you did not run. Stop.

Choice stages (S3 concepts, S4 directions): load `structure-direction`;
produce the lean or three-option set the brief asks for; run uniq once per
option and revise a failure once. Never invent the CD's pick.
