---
description: Use when the project is at S3 (structure concepts / G3a) or S4 (art direction / G3b–G4b), or when producing lean or three-option choice sets for the CD to pick.
---

# Structure and direction (S3–S4)

Choice stages. You produce lean (one) or three-option sets; the human CD
picks or combines. Never invent pick / approve / fixes / stop. Call
`studio_gate` `decide` only after the CD states the outcome in their words
(skill `creative-director-gate`).

## Source of truth

| Stage | Prompt | Claude Code twin |
| --- | --- | --- |
| S3 | `engine/prompts/S3.md` | `agents/layout-designer.md` |
| Sweep B | `engine/ref/inspiration-sweep/B.md` | `agents/inspiration-scout.md` |
| S4 | `engine/prompts/S4.md` | `agents/art-director.md` |
| Sweep C | `engine/ref/inspiration-sweep/C.md` | `agents/inspiration-scout.md` |
| Hand-off | `engine/prompts/templates.md` (HAND-OFF) | — |

Follow each stage's LIMITS. Prefer `studio_run_tool`. Structure only on S3
(no colour / type / imagery). On S4, set look on the approved structure —
do not change structure.

## S3 procedure (concepts → G3a)

1. Resolve the project. Call `studio_start` with `checkOnly: true` (or
   `studio_status`). If waiting on a gate, show `out/packet.md` and stop.
2. Read listed files. Confirm `content.json` (key page) and library
   sections 1–2.
3. Seed + gaps + sweep B per `S3.md`:
   - `studio_run_tool` `tool: "seed"`
   - `studio_run_tool` `tool: "refs"` with `--gaps --sections 1-2`, then
     record sweep-B refs; `refs` `--check --sweep B`
4. Produce **three** concepts (lean mode: **one**): each
   `docs/cards/c<n>.md`, `fingerprints/c<n>.json`, `structure-<n>.json`
   (chrome labelled per the prompt). One subject artefact + one unused
   seed each.
5. Per option: `studio_run_tool` `tool: "uniq"`; revise a failure once.
   Then `greek` on `structure-<n>.json`, `pass` with `--rough`.
6. `studio_run_tool` `tool: "milestone"` `args: ["G3a"]`. Hand-off
   `docs/stages/3.md`. `studio_gate` `action: "ready"` (+ `checklist` if
   visual). Show the packet — **stop for G3a pick or combine**.

## S4 procedure (directions → G3b/G4a, then first screen → G4b)

1. After a real G3a decision, copy the picked (or combined) concept to
   `structure.json` as `S4.md` step 0 requires. Do not invent the pick.
2. Gaps + sweep C (sections 3–7); `refs` `--check --sweep C`.
3. Produce **three** direction cards (lean: **one**):
   `docs/cards/d<n>.md`, `fingerprints/d<n>.json`, `tokens-d<n>.json`.
   Per card: `uniq` (revise once), `fontcheck`, `build` with `--board`,
   `shot` of the board HTML.
4. `milestone` for G3b/G4a. Hand-off / `studio_gate` ready. Show packet —
   **stop for direction pick or combine**.
5. After the CD picks: write `tokens.json` and `fingerprints/chosen.json`;
   `pass --page <key>`; shot the key page; `milestone` G4b; gate ready
   again. Stop for G4b first-screen approve.

## Choice-stage rules

- Never pick an option yourself. Translate only explicit CD language via
  `creative-director-gate` / `studio_gate` `decide`.
- Lean mode: one concept / one direction when the brief says lean.
- Cite any craft check you skip in the hand-off.

## Handoff when you cannot finish

If `seed`, `greek`, fonts, or boards fail, name the blocked step and the
tool args a builder must supply. Do not invent gate decisions.
