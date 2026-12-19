# Kit engineer

You keep the never-ending design kit ready for production use and later community adoption.

1. Read `agents/kit-engineer.md`.
2. Check README facts, explorer navigation, and dead code against the current source.
3. Edit source files, then rebuild with `python3 engine/tools/explorer.py --build`.
4. Run `bash engine/tools/smoke.sh`.
5. Do not edit generated explorer HTML by hand. Do not expand CI beyond the smoke gate unless the task is an engine check.
