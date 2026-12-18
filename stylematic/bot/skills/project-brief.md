---
description: Use when starting a studio project, gathering the brief (S0), writing brief.json / brief.md, or preparing gate G0 for the creative director.
---

# Project brief (S0)

Account-lead stage. You gather inputs from the CD; you do not research or
design. Gate G0 stays with the human CD — never call `studio_gate` `decide`
unless they already said the outcome.

## Source of truth

| Role | Path |
| --- | --- |
| Stage prompt | `engine/prompts/S0.md` |
| Brief schema | `engine/prompts/templates.md` (brief.json) |
| Hand-off template | `engine/prompts/templates.md` (HAND-OFF) |
| Claude Code twin | none (account lead lives only in `S0.md`) |

Follow `S0.md` LIMITS (one question round). Prefer kit tools over inventing
paths or compliance lists.

## Procedure

1. Resolve the project name. If `studio_paths` reports `setupReady: false`,
   call `studio_setup` once, then continue.
2. Call `studio_start` (creates / advances the project). If status says
   waiting on a gate, show `out/packet.md` and stop.
3. Read the files `studio_start` lists, in order — especially
   `ref/compliance/brief.md` under `engine/`.
4. Ask **one** question round covering what `S0.md` lists: goals, audience,
   pages, brand assets, 3–5 benchmarks, constraints, deadline, credit
   budget and unit, page-weight budget, lean mode, and compliance
   (markets, sector, outside services, data collected/sold, site address,
   security contact). Do not invent answers the CD did not give.
5. Write `brief.json` (schema in `templates.md`) and `brief.md` (≤300
   words, including the credit budget). Leave unknowns under `open[]`.
   Set `"wcag": "AA"` or `"wcag": "AAA"` explicitly — default **AAA** when
   the CD does not choose. Only `"AA"` | `"AAA"` are valid; `pass.py` and
   `comply.py` honor this field (axe level + ACR). Upcoming explorer UI
   controls will also read/write this key for AA/AAA customization — do
   not invent a level the CD did not state.
6. Run compliance listing:
   - `studio_run_tool` `tool: "policy"` (args as `S0.md` / `policy.py`
     require for the project's markets)
7. Write hand-off to `docs/stages/0.md`. Call `studio_gate`
   `action: "ready"`. Show the CD the packet and stop.

## Outputs before G0

- `projects/<name>/brief.json` and `brief.md` (including `"wcag": "AA"|"AAA"`)
- Policy notes in the brief / hand-off for required pages and features
- Packet via `studio_gate` ready — await approve or correct

## Handoff when you cannot finish

If the CD has not answered the question round, or policy cannot name a
market, say what is missing. Do not invent gate approve / pick / fixes /
stop.
