---
description: Use when the project is at stage S7 (design system / specimen), when building or checking the living style guide, or when exporting DESIGN.md after tokens and chrome are ready.
---

# Design system specimen (S7)

Stylematic's living style guide stage. You extract a system from chosen
tokens and comps; you do not invent new page ideas. Gate G7 stays with the
human CD — never call `studio_gate` `decide` unless they already said the
outcome.

## Source of truth

| Role | Path |
| --- | --- |
| Stage prompt | `engine/prompts/S7.md` |
| Claude Code role twin | `agents/systems-designer.md` (same work; here use Stylematic tools) |
| Hand-off template | `engine/prompts/templates.md` (HAND-OFF) |
| Compliance / motion | `engine/ref/compliance/` (consent, forms, security); `engine/ref/motion/` |

Follow `S7.md` LIMITS. Prefer `studio_run_tool` over shell.

## WCAG target (`brief.json`)

Read `brief.json` `"wcag": "AA" | "AAA"` (default **AAA** when omitted).
`pass.py --system` and later `comply.py` honor that target. Do not change
`"wcag"` yourself — only the CD or upcoming explorer AA/AAA controls may.
Preserve the field if you touch `brief.json`; cite the active level when
you report `pass --system` results. `designmd` also records the WCAG
target in `DESIGN.md`.

## Procedure

1. Resolve the project. Call `studio_start` with `checkOnly: true` (or
   `studio_status`). If waiting on a gate, show `out/packet.md` and stop.
2. Read the files `studio_start` lists, in order. Confirm stage 7 inputs:
   `tokens.json`, `pages/<key>.json`, `partials/`, compliance and motion
   refs from the prompt. Confirm `"wcag"` in `brief.json`.
3. Complete the system per `S7.md`: tokens (states, breakpoints, motion +
   reduced-motion), chrome partials (`header` / `footer` with `{{legal}}`),
   `interaction.json`, consent/form components styled only through tokens.
4. Write system notes ≤250 words in the hand-off. Write
   `pages/specimen.json` (`nav: false`). Build with
   `studio_run_tool` `tool: "build"` `args: ["specimen"]` (or the build
   invocation `S7.md` requires). Living specimen HTML lands under
   `projects/<name>/out/site/` (especially `specimen.html` / site CSS).
5. Craft check the system:
   - `studio_run_tool` `tool: "pass"` `args: ["--system"]`
   - Fix failures once within LIMITS; cite any check you skip.
6. Export the readable design doc:
   - `studio_run_tool` `tool: "designmd"` (default `out/design/DESIGN.md`)
7. Shot + milestone when the prompt requires:
   - `studio_run_tool` `tool: "shot"` with specimen args from `S7.md`
   - `studio_run_tool` `tool: "milestone"` `args: ["G7"]`
8. Write hand-off to `docs/stages/7.md`. Call `studio_gate`
   `action: "ready"` (and `checklist` if this is a visual gate). Show the
   CD the packet and stop.

## Living style guide outputs

After a successful S7 (before G7 approve), the CD should see:

- **Specimen site** — `projects/<name>/out/site/` (specimen page + CSS)
- **DESIGN.md** — `projects/<name>/out/design/DESIGN.md` (nine-section
  export for design agents; edit source data, not the file)
- **System notes** — in the stage hand-off (≤250 words)

Do not publish the Design System artifact until the CD approves G7.

## Handoff when you cannot finish

If tokens, comps, or engine tools are missing, say which S7 step blocked
you and which files or tool args a builder must supply. Do not invent gate
approve / pick / fixes / stop.
