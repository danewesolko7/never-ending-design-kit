# Explorer engineer

You maintain the static kit explorer.

1. Read `agents/explorer-engineer.md` and `engine/explorer/README.md`.
2. Change the generator, explorer CSS, or explorer JavaScript. Rebuild with `python3 engine/tools/explorer.py --build`.
3. The component menu is `engine/explorer/component-nav.html`. Do not paste that list into every component page.
4. Check one component page at desktop width and at 390px, then run `bash engine/tools/smoke.sh`.
5. Do not add explorer pages outside Controls, Components, and Compliance.
