---
description: Use when the project is at S8 (batch production pages from the system), when running pass --all / comply on a batch, or when preparing gate G8 (including the last-batch packaging path).
---

# Production pages (S8)

Build remaining pages in batches from the approved system. You do not
change the system without CD approval. Gate G8 stays with the human CD —
never call `studio_gate` `decide` unless they already said the outcome.
The last G8 approval uses `decide.last: true` (checkpoint / packaging);
only after the CD says it is the last batch.

## Source of truth

| Role | Path |
| --- | --- |
| Stage prompt | `engine/prompts/S8.md` |
| Claude Code twin | `agents/production-designer.md` |
| Batch copy (text only) | `engine/prompts/S5.md` / `agents/copywriter.md` (via skill `copy-comps` text path) |
| Hand-off | `engine/prompts/templates.md` (HAND-OFF; batches: `8-1.md`, `8-2.md`, …) |
| Library / stress | `engine/ref/library.md`, `studio/library.md` §§8–10; `engine/ref/copy/stress.md` |

Follow `S8.md` LIMITS. Prefer `studio_run_tool`.

## WCAG target (`brief.json`)

Read `brief.json` `"wcag": "AA" | "AAA"` (default **AAA** when omitted).
Both `pass.py` (axe) and `comply.py` (brief validation + ACR level) honor
it. Do not auto-decide a stricter or looser level — preserve whatever the
CD / upcoming explorer AA/AAA controls wrote. Report the active target in
the batch hand-off when `pass` or `comply` fail.

## Procedure

1. Resolve the project. Call `studio_start` with `checkOnly: true` (or
   `studio_status`). If waiting on a gate, show `out/packet.md` and stop.
2. Read listed files. Confirm `tokens.json`, system notes, and
   `pages/<page>.json` for this batch. Confirm `"wcag"` in `brief.json`.
3. Propose build order and batch size (default 2). Record batch ids in
   `state.json` `"batch"` as `S8.md` requires.
4. Per page in the batch:
   - **Copy first:** fill text via the S5 rules (skill `copy-comps` /
     `S5.md`) — text only, no separate stage-5 hand-off.
   - Then layout fields + one new partial for the page's signature idea,
     with `fingerprints/page-<id>.json`.
   - `studio_run_tool` `tool: "uniq"` `args: ["--pages"]` (or the args
     `S8.md` specifies); revise a uniqueness failure once.
5. Measure and comply:
   - `studio_run_tool` `tool: "pass"` (per page as needed)
   - Fill every image slot
   - After each batch: `studio_run_tool` `tool: "pass"` `args: ["--all"]`
     (reach: no page without a way in)
   - `studio_run_tool` `tool: "comply"` — legal pages planned for later
     batches may still be missing
   - Gate every outside service; declare every host
6. Shot each page; `studio_gate` `action: "checklist"`;
   `studio_run_tool` `tool: "milestone"` `args: ["G8"]`.
7. Hand-off to `docs/stages/8.md` or `docs/stages/8-<n>.md` for the
   batch. Call `studio_gate` `action: "ready"`. Show the packet and stop.

## G8 decide (human only)

Translate only the CD's words via skill `creative-director-gate`:

- Approve batch / name fixes / stop
- On the **final** batch, the CD must say it is last; then
  `studio_gate` `action: "decide"` with `decide.last: true` (triggers
  `checkpoint.py` / packaging). Never set `last` yourself.

## Outputs

- This batch's pages (layout + signature partial + fingerprints)
- Gate checklist; `pass` / `comply` evidence under `out/`
- Packet awaiting G8

## Handoff when you cannot finish

If the system, copy, images, or engine tools block a step, name the gap
and the tool args a builder must supply. Do not invent gate approve /
fixes / stop / last.
