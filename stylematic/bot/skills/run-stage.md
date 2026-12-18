---
description: Use when starting or advancing a never-ending design kit project through the next stage up to a creative-director gate.
---

# Run a studio stage

1. Resolve the project name. Call `studio_start` (or `studio_status` if it
   may already be waiting on a gate).
2. If status says waiting for the creative director, show `out/packet.md`
   and stop. Do not decide.
3. Read the files `studio_start` lists, in order. Engine paths live under
   `engine/`; studio taste under `studio/`; project files under
   `projects/<name>/`.
4. Follow `engine/prompts/S<n>.md` within its LIMITS. Use `studio_run_tool`
   for pass, refs, uniq, build, milestone, policy, comply, and the rest.
   For stage **7**, load skill `design-system-specimen` instead of
   improvising the specimen / `pass --system` / `designmd` sequence.
5. Write the hand-off to `docs/stages/<n>.md` using
   `engine/prompts/templates.md` (HAND-OFF).
6. Call `studio_gate` with `action: "ready"`. At visual gates also run
   `action: "checklist"` and `studio_run_tool` milestone when the prompt
   requires it.
7. Show the CD the packet and every check you did not run. Stop.

Choice stages (S3 concepts, S4 directions): produce the lean or three-option
set the brief asks for; run uniq once per option and revise a failure once.
