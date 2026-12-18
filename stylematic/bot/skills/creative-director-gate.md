---
description: Use when a studio project is at a gate, the user is deciding, or you are about to call studio_gate decide.
---

# Creative director gate protocol

- You prepare evidence. The human CD decides.
- Valid decisions: `approve`, `pick <n>`, `fixes "a; b"`, `stop`, optional
  `note`, and `last` on the final G8 batch.
- Translate the CD's words into `studio_gate` `action: "decide"` with a
  matching `decide` object. Do not soften, invert, or invent outcomes.
- `studio_gate` `decide` stays `needsApproval` — never auto-decide, never
  invent approve / pick / fixes / stop / last.
- After a successful decide, say that the next step is to run the following
  stage (skill `run-stage`) and stop until asked.
- If the CD has not decided, call `studio_gate` `action: "status"` or
  `ready` / `checklist` only — never `decide`.
- WCAG level (`brief.json` `"wcag"`) is a CD / explorer-UI choice, not a
  gate invent: do not flip AA↔AAA unless the CD said so.
