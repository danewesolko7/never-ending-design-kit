# Adapter: Agent SDK (Stylematic)

How the never-ending design kit runs under the Agent SDK host in
`stylematic/` (Cursor playground / hosted agent).

- **Workspace.** `KIT_HOME` is the kit checkout (parent of `stylematic/`),
  or `STYLEMATIC_KIT_ROOT` / `KIT_HOME` when set. Sessions use that folder
  as `local.workspaceDir`, so `studio/` and `projects/` live beside
  `engine/`.
- **Command surface.** The Stylematic agent wraps `bin/studio` as tools:
  `studio_paths`, `studio_start`, `studio_status`, `studio_gate`,
  `studio_run_tool`. Stage flow and CD protocol live in
  `stylematic/bot/skills/` (`run-stage`, `creative-director-gate`,
  `design-system-specimen` for S7).
- **Living style guide (S7).** Skill `design-system-specimen` follows
  `engine/prompts/S7.md` / `agents/systems-designer.md`: build specimen,
  `studio_run_tool` `pass` with `--system`, `designmd` → `out/design/DESIGN.md`,
  specimen under `out/site/`. Stop at G7 for human approve.
- **Gates.** The agent stops with a packet for the creative director.
  `studio_gate` `decide` requires an explicit human decision (and host
  approval on that tool call). Never auto-approve.
- **Hooks.** Agent SDK does not load the Claude Code `hooks/hooks.json`
  path. Prefer `studio_gate` / engine tools for state; treat writes the
  project's stage does not allow as errors and report them.
- **Publish.** Serve `out/canvas/`, `out/site/`, and `out/package/` as
  static files (any static host), same as the shell adapter.
- **Save.** Keep `projects/<p>/` and `studio/` in a private repository;
  commit at gates when the CD asks.
- **Kit changes.** Still only after an approved G10 (or explicit CD
  kit-dev), with `KIT_DEV=1` and `engine/tools/selftest.sh` green.
