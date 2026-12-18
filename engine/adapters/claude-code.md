# Adapter: Claude Code (optional / legacy)

Optional host notes if you still attach the kit to Claude Code. The product path is the **kit
explorer** and **`bin/studio`** on your machine—not slash commands or plugin skills.

How the neutral steps the tools print ("save", "publish") map when that host is used:

- **Workspace.** Open the host in the studio's workspace: the folder holding `studio/` (a private
  repository) and `projects/`. That folder is `KIT_HOME`. Prefer calling `bin/studio` from the kit
  checkout with `KIT_HOME` set.
- **CLI.** Use `bin/studio start`, `gate`, `tool`, `explore`, `status`/`paths` instead of IDE slash
  commands. Stage prompts remain under `engine/prompts/`.
- **Hooks.** If the host loads `hooks/hooks.json`, they enforce gates, rebuild after page edits, and
  log reads for usage. Outside a studio workspace the hook exits at once.
- **Save.** Commit `projects/<p>/` and `studio/` at each gate when the CD asks (private repository).
- **Publish.** Serve `out/canvas/`, `out/site/` and `out/package/` as static files (any static host).
- **Kit changes.** Only after an approved G10 (or explicit CD kit-dev), with `KIT_DEV=1` and
  `engine/tools/selftest.sh` green.
