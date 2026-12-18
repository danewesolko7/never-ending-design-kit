---
description: Use when the project is at S1 (research / benchmarks / stock) or S2 (sitemap / content plan), or when preparing gates G1–G2.
---

# Research and content (S1–S2)

Find and verify facts, capture benchmarks, source stock (S1); then plan
sitemap and sections without writing page prose (S2). Gates G1 and G2 stay
with the human CD — never call `studio_gate` `decide` unless they already
said the outcome. G1 may ride with G2 when the packet says so.

## Source of truth

| Stage | Prompt | Claude Code twin |
| --- | --- | --- |
| S1 | `engine/prompts/S1.md` | `agents/researcher.md` |
| Sweep A (before / with S1) | `engine/ref/inspiration-sweep/A.md` | `agents/inspiration-scout.md` |
| S2 | `engine/prompts/S2.md` | `agents/content-strategist.md` |
| Hand-off | `engine/prompts/templates.md` (HAND-OFF) | — |

Follow each stage's LIMITS. Prefer `studio_run_tool` over shell. Same work
as the role agents; here use Stylematic tools.

## S1 procedure

1. Resolve the project. Call `studio_start` with `checkOnly: true` (or
   `studio_status`). If waiting on a gate, show `out/packet.md` and stop.
2. Read the files `studio_start` lists. Confirm `brief.json` and sweep-A
   refs. Add to `references.jsonl`; never duplicate a reference.
3. Follow `S1.md`: primary-source facts (`WebFetch`), fact table with
   `[CONFLICT]` marks, benchmark captures via
   `studio_run_tool` `tool: "shot"` (widths / out paths from the prompt).
   If browse / network is blocked, ask the CD or record an open item —
   do not invent screenshots.
4. Sweep A: 6–10 subject artefacts into `references.jsonl`, then
   `studio_run_tool` `tool: "refs"` `args: ["--check", "--sweep", "A"]`.
5. Fill `image-brief.json` and download licence-free stock into `images/`
   per the prompt (no client photos; record URL, author, licence).
6. Write `research.md` (≤600 words). Hand-off to `docs/stages/1.md`.
   Call `studio_gate` `action: "ready"` (and `checklist` if required).
   Show the packet; stop unless the CD already decided and you are
   continuing into S2 after a real G1 decision.

## S2 procedure

1. Confirm stage 2 inputs: `brief.json`, `research.md`,
   `ref/content-form-map/`, `ref/compliance/pages.md`.
2. Follow `S2.md`: sitemap; per-page sections (purpose, fact ids,
   real-world form, word count); plan every legal page markets require.
3. `studio_run_tool` `tool: "comply"` `args: ["--plan"]` — recommended
   pages may stay warnings.
4. Write `content.json` and a ≤250-word summary in the hand-off
   (`docs/stages/2.md`). Call `studio_gate` `action: "ready"`. Show the
   packet and stop.

## Outputs

| Stage | Artifacts |
| --- | --- |
| S1 | `research.md`, `image-brief.json`, `images/`, updated `references.jsonl` |
| S2 | `content.json`, compliance plan via `comply --plan` |

## Handoff when you cannot finish

If primary sources, stock licences, or engine tools block a step, name the
gap. Do not invent gate approve / pick / fixes / stop.
