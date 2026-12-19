# Adapter: Agent SDK (Stylematic)

How the never-ending design kit runs under the Agent SDK host in
`stylematic/` (Cursor playground / hosted agent).

- **Workspace.** `KIT_HOME` is the kit checkout (parent of `stylematic/`),
  or `STYLEMATIC_KIT_ROOT` / `KIT_HOME` when set. Sessions use that folder
  as `local.workspaceDir`, so `studio/` and `projects/` live beside
  `engine/`.
- **First run.** Once per machine, install the pinned cache (axe-core,
  playwright + Chromium) with `bash engine/tools/setup.sh` from the kit
  root (`KIT_HOME` set), or Stylematic `studio_setup`. Status and start
  `--check` skip setup on purpose; without the cache, kitcheck reports
  missing axe-core. `studio_paths` reports `setupReady`.
- **Command surface.** The Stylematic agent wraps `bin/studio` as tools:
  `studio_paths`, `studio_setup`, `studio_start`, `studio_status`,
  `studio_gate`, `studio_run_tool`. Stage flow and CD protocol live in
  `stylematic/bot/skills/` (`run-stage`, `creative-director-gate`,
  `project-brief` for S0, `research-content` for S1–S2,
  `structure-direction` for S3–S4, `copy-comps` for S5–S6,
  `design-system-specimen` for S7, `production` for S8).
- **Pipeline skills.** Skills point at `engine/prompts/S0.md`–`S8.md` and
  twin role docs in `agents/` (researcher through production-designer,
  inspiration-scout, visual-designer, information-architect). Explorer catalog changes load
  `visual-design` and the `visual-designer` subagent, and
  `information-architecture` and the `information-architect` subagent. S3 needs `studio_run_tool` `seed`. S7 builds the
  living style guide: specimen under `out/site/`, `pass --system`,
  `designmd` → `out/design/DESIGN.md`.
- **WCAG.** `brief.json` `"wcag": "AA"|"AAA"` (default AAA). `pass.py` and
  `comply.py` honor it. Stage guides teach read/write of this field; the
  kit explorer Controls UI also sets it. Agents must not invent a level.
- **Gates.** The agent stops with a packet for the creative director.
  `studio_gate` `decide` requires an explicit human decision (and host
  approval on that tool call — `needsApproval`). Never auto-approve.
- **State.** Prefer `studio_gate` / engine tools for project state; treat
  writes the project's stage does not allow as errors and report them.
- **Publish.** Serve `out/canvas/`, `out/site/`, and `out/package/` as
  static files (any static host), same as the shell adapter.
- **Save.** Keep `projects/<p>/` and `studio/` in a private repository;
  commit at gates when the CD asks.
- **Kit changes.** Still only after an approved G10 (or explicit CD
  kit-dev), with `KIT_DEV=1` and `engine/tools/selftest.sh` green.
