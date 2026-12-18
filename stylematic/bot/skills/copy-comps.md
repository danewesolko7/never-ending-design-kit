---
description: Use when the project is at S5 (copy into pages JSON) or S6 (key-page comps / craft passes), or when preparing gates G5–G6.
---

# Copy and comps (S5–S6)

Write sourced copy into page JSON (S5), then finish the key-page comp in
three craft passes (S6). Gates G5 and G6 stay with the human CD — never
call `studio_gate` `decide` unless they already said the outcome. G5 may
ride with G6 or G8 when the packet says so.

## Source of truth

| Stage | Prompt | Claude Code twin |
| --- | --- | --- |
| S5 | `engine/prompts/S5.md` | `agents/copywriter.md` |
| S6 | `engine/prompts/S6.md` | `agents/comp-designer.md` |
| Hand-off | `engine/prompts/templates.md` (HAND-OFF) | — |
| Copy tells | `engine/ref/copy/tells.md` | — |
| Craft passes | `engine/ref/craft-pass/passes.md` | — |

Follow each stage's LIMITS. Prefer `studio_run_tool`. Same work as the
role agents; here use Stylematic tools.

## WCAG target (`brief.json`)

Read `brief.json` `"wcag": "AA" | "AAA"`. When the key is missing, tools
treat the target as **AAA** (default). `pass.py` runs axe at that level;
`comply.py` validates the value and uses it for the ACR template.

- Only the CD (or upcoming explorer AA/AAA controls that write
  `brief.json`) may change `"wcag"`. Do not invent or “upgrade” a level.
- If you edit `brief.json` for another reason, preserve `"wcag"` or set it
  explicitly to `"AA"` or `"AAA"` — never another string.
- Cite the active target in the hand-off when you run `pass`.

## S5 procedure (copy → G5)

1. Resolve the project. Call `studio_start` with `checkOnly: true` (or
   `studio_status`). If waiting on a gate, show `out/packet.md` and stop.
2. Read the files `studio_start` lists. Confirm `content.json` sections,
   the chosen card's voice line, facts marked use-yes, and (for legal
   pages) `ref/compliance/pages.md`.
3. Follow `S5.md`: write each section's text straight into
   `pages/<page>.json` to its word count, plus title and meta. Mark
   unsourced figures `[NEW]`. Plain language at the brief's reading
   level. Legal pages cover every topic `pages.md` lists for the markets;
   a non-English site also gets `brief.json` `compliance.consent_text`.
   Never mark `legal_review` done — a lawyer does.
4. At stage 5 the task is the **key page**. (At stage 8, skill
   `production` asks for batch text only — write text and return without
   a stage-5 hand-off; production closes the batch.)
5. Check: each section within 10% of its word count;
   `studio_run_tool` `tool: "pass"` on the page reports reading level and
   copy tells (`copy:<id>`). Honor `brief.json` `"wcag"`.
6. Hand-off to `docs/stages/5.md`. Call `studio_gate` `action: "ready"`.
   Show the packet and stop (unless G5 rides with a later gate the CD
   already opened).

## S6 procedure (comps → G6)

1. After a real G5 path (or when the packet says copy rides with G6),
   confirm inputs: `structure.json`, `tokens.json`, `pages/<key>.json`,
   `ref/craft-pass/passes.md`, `studio/taste-checks.md`.
2. Follow `S6.md`: write `partials/` (HTML + CSS, prefixed classes,
   colours only from tokens) and the page's layout fields.
3. Three passes (type; space and image; finish): edit by diff;
   `studio_run_tool` `tool: "pass"` `args: ["--page", "<key>"]`; fix only
   flagged items. Screenshots after pass 3 only
   (`studio_run_tool` `tool: "shot"`). Accessibility fails/passes against
   the brief's `"wcag"` target.
4. `studio_gate` `action: "checklist"`;
   `studio_run_tool` `tool: "milestone"` `args: ["G6"]`.
5. Hand-off `docs/stages/6.md`. `studio_gate` `action: "ready"`. Show the
   packet — **stop for G6 approve or named fixes**. Apply CD fixes as
   diffs only after a real decide via `creative-director-gate`.

## Outputs

| Stage | Artifacts |
| --- | --- |
| S5 | Text fields in `pages/<page>.json` (no separate copy file) |
| S6 | Built key page, partials, gate checklist |

## Handoff when you cannot finish

If facts, fonts, images, or engine tools block a step, name the gap. Do
not invent gate approve / pick / fixes / stop.
