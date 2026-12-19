# Never-ending design kit

A local product for shipping WCAG-compliant public front-ends: a kit-native **explorer** to set
AA/AAA controls and browse the component catalog, plus a gated **studio engine** that takes a
project from brief to package under creative-director (CD) checkpoints.

**Who it is for.** Local government and civic agencies that need compliant sites faster—on the
path to public-sector accessibility duties through **2028** (and nearer mandates such as ADA
Title II and the EU Accessibility Act). The kit is not legal advice; it makes pages, contrast,
and market rules enforceable so counsel can review drafts instead of inventing the stack.

**Where we are (2026-12).** The living catalog is shippable: interactive **Controls** (civic
presets, markets, AA/AAA contrast gates, exportable `brief.json` / tokens), a civic
**atomic component** catalog (atoms → molecules → organisms → templates → pages), and
**Compliance** markets as data. The studio pipeline (S0–S10) and craft checks remain the build
path. Inspiration still comes from a starter technique library plus live web sweeps. Every
project starts from the same clean kit and never changes it. The kit is never versioned: `main`
is the kit, and git keeps its history.

**Direction.** This is becoming a web app / product you run on your machine (explorer + studio),
not an IDE-plugin workflow.

Origin: Dane Wesolko’s [automated front-end style guide](https://danewesolko.medium.com/automated-front-end-style-guide-design-328e888557da) idea, turned into a runnable studio.

## Run locally

Needs **Node 20+** and **Python 3.9+** (standard library only, no pip packages). First run needs
network once: setup installs pinned tools (axe-core, playwright + Chromium, fonts) into
`$KIT_CACHE` (default `~/.cache/design-kit`).

```bash
git clone https://github.com/danewesolko7/never-ending-design-kit.git
cd never-ending-design-kit
export KIT_HOME="$PWD"
bash engine/tools/setup.sh
```

Create a studio workspace (taste + projects) beside the engine if you do not have one yet:

```bash
cp -R studio.example studio   # once; keep studio/ in a private repo
mkdir -p projects
```

### Kit explorer (primary UI)

Static HTML/CSS catalog—open it in a browser. Rail:

1. **Controls** — civic presets (US local, California, EU public, UK public), WCAG 2.2 AA/AAA,
   token colors with live contrast gates, required-pages preview from `policy.py` rules, apply
   theme in-session, export `brief.json` / `tokens.json` / `tokens.css` / pages checklist
   (export stays locked until contrast and markets pass).
2. **Components** — a landing page, then one page per component
   (406 components, token-driven `engine/components/`). The side navigation lists every
   component under Components. Atoms, Molecules, Organisms, Templates, and Pages start open.
   The overview introduces the catalog. It is not the list.
3. **Compliance** — 34 jurisdictions, consent modes, and laws as data for `policy.py` /
   `comply.py`.

Layout primitives stay in `engine/primitives/` (not on the rail). S0–S10 stages and S7 specimens
stay in the studio engine / per-project builds.

```bash
bin/studio explore                 # builds engine/explorer/ → http://127.0.0.1:8765/
bin/studio explore --port 9000
python3 engine/tools/explorer.py --build   # regenerate pages only
```

Hosted copy (when published): [kit-explorer](https://kit-explorer.apps.grok.bot).

### Studio CLI

`bin/studio` drives the same engine from any shell: start a project, advance stages, record CD
decisions, run craft checks, build and package. Host adapters under `engine/adapters/` describe
save/publish for optional agent hosts; the product path is explorer + CLI on your machine.

| Command | Does |
|---|---|
| `bin/studio start <project>` | start or resume a project; prints stage and status |
| `bin/studio paths` | print engine, studio, and current project paths |
| `bin/studio gate …` | gate ready / decide / status / checklist / reopen / retro |
| `bin/studio tool <name> …` | run an engine tool (`pass`, `build`, `comply`, …) |
| `bin/studio explore [--port N]` | open the kit explorer |

Roles in `agents/` document stage work (research, direction, systems, production, …), the explorer visual designer, the explorer information architect, and the kit, explorer, and release engineers. Choice
stages (concepts at S3, directions at S4) produce options for the CD to pick. Stage prompts live
under `engine/prompts/` (S0–S10). Gates (`gate.py`) and optional `hook.py` keep structure, tokens,
and packaging in order when an agent host is attached; the CLI and explorer stand alone.

Optional: **Stylematic** (`stylematic/`) is an Agent SDK host wrapping `bin/studio` for automated
stage runs. See `stylematic/README.md` and `engine/adapters/agent-sdk.md`. First run still needs
`setup.sh` so axe-core and Chromium are cached.

## Layers
| Folder | Holds | Changes |
|---|---|---|
| `engine/` | stage prompts (P0, S0–S10, templates), rules, ref (starter library), primitives, components, explorer, tools, settings, pinned deps, adapters, fixtures | only at an approved G10, with the self-test passing |
| `stylematic/` | optional Agent SDK host over `bin/studio` | with the engine |
| `bin/` | CLI launcher (`studio`) | with the engine |
| `agents/` | role write-ups for each studio stage (human/agent-readable) | with the engine |
| `studio/` | one studio's taste, library, registry, history, `studio.json` (private repo; ignored here) | at packaging (library, registry) and by the CD (taste) |
| `projects/` | one folder per project (ignored here) | at every gate |

`KIT_HOME` is the workspace holding `studio/` and `projects/` (usually the kit checkout root).
The engine never holds a studio or project value: `kitcheck.sh` fails on any name listed in
`studio/studio.json` identifiers, and on colours in the text of `engine/ref/` or `engine/rules/`.

## Compliance
Every project names its markets in `brief.json` `compliance{}` (S0): codes such as `EU`, `DE`, `UK`, `US-CA`,
`CA-QC`, `BR`, `ZA`, `AU`, `JP`, or `"all"` for all 34 in `engine/ref/compliance/jurisdictions.json`, plus the
sector, every outside service with its purpose and category, and what the site does with data (forms, sales,
accounts, a newsletter, children, selling or sharing). The rules are data, so a new market is a new row.
Explorer Controls can write a complete civic brief (markets + sector + flags) so `policy.py` sees the same shape.
- `policy.py` prints what the markets require: pages, topics each page must cover, features and manual items.
- `comply.py --plan` (S2) fails a sitemap that leaves out a required page (privacy notice, accessibility statement,
  cookie policy, privacy choices, legal notice or Impressum, terms, returns, PAIA manual, 404).
- `comply.py` (S8, S9) checks the built site: required pages and their topics; footer links on every page;
  the consent banner in a real browser (nothing outside "necessary" loads before a choice, reject is as easy as
  accept, no ticked boxes, the choice is remembered and reopens from the footer, Global Privacy Control turns
  marketing off); forms (privacy link, nothing ticked); every outside host declared; markup a strict Content
  Security Policy allows; `security.txt`; canonical links, favicon, `robots.txt` and `sitemap.xml`.
- `build.py` adds the legal footer, the kit's consent banner when the site tracks, and writes `_headers` (CSP, HSTS
  and the rest), `security.txt`, `robots.txt` and `sitemap.xml`. Right-to-left languages get `dir="rtl"`.
- Accessibility: axe-core at WCAG 2.2 AAA by default (`"wcag": "AA"` for the AA floor—common for public-sector
  statutes; Controls defaults civic presets to AA). Also 44px targets, focus, reduced motion, reflow at 320px,
  reading level, layout shift and largest paint. See `engine/ref/compliance/wcag-levels.md`.
- Packaging blocks while `comply.py` fails. `out/package/compliance/` holds the checklist (laws, every requirement,
  manual items), a data inventory, a WCAG 2.2 conformance report template and the same headers for Netlify,
  Cloudflare Pages, nginx, Apache and Vercel.

The kit checks that pages, links and behaviour exist and work. It is not legal advice: policy pages are drafts
until a lawyer approves them, and `compliance.legal_review` stays `pending` (a client item at packaging) until then.

## Inspiration
- `engine/ref/library.md`: the starter library, 122 techniques with public sources, by section (page forms, grid,
  type, colour, image, texture, motion, data, proof, conversion, notation, avoid).
- `studio/library.md`: the studio's own rows and Proven marks, added to at packaging.
- Sweeps A (subject, S1), B (structure, S3) and C (aesthetic, S4): `refs.py --gaps` names the thin sections; an
  inspiration pass searches the web for those, opens every page it cites, and records one technique per reference in
  the project's `references.jsonl` (`refs.py --check`). References the build used go to the studio library.
- `uniq.py` checks every option against the studio's past projects and against common tool defaults
  (`engine/ref/defaults.json`: the faces, accents and trend looks AI design tools reach for), so the first build is
  checked too.
- `ref/motion/` (when and how things move, the one motion moment per page) and `ref/copy/` (copy tells, worst-case
  content) feed the direction, copy and system stages. img2threejs is documented there as an optional 3D add-on.
- `studio browse` drives the pinned Chromium through the Playwright agent CLI: open a benchmark or a built page,
  hover, Tab, scroll and snapshot it, with files kept in the project's `out/browse/`.

## Craft checks
`pass.py` measures every page at 1440, 768, 390 and 320: accessibility (axe-core), widows, overlaps, targets, meta,
headings, code standard, page weight, copy expansion, reading level, layout shift and largest paint, plus:
- **slop**: the impeccable detector (62 deterministic rules for generated-looking UI, pinned, telemetry off), at 1440
  and 390, one check per rule so the CD can override one at a time;
- **copy**: copy tells (`tells.py`): stand-in words, stock lines, residue fail; capped devices warn;
- **stress**: a 30-letter compound and a long email in every heading, text block and link at 320px;
- **spacing**: the WCAG 1.4.12 text-spacing overrides at 390px;
- **keyboard**: Tab through every page: skip link first, every control reached, no trap, a visible ring, and the
  focused control never under a fixed bar;
- **motion-css** (`--system`): no transition on "all" or layout properties, no `scale(0)`, no ease-in, interface
  transitions at 500ms or less.

`designmd.py` exports the system as a nine-section `DESIGN.md` that design agents read; the package includes it.

## Changing the kit
After an approved G10 (or a CD instruction): set `KIT_DEV=1` (hooks otherwise refuse engine edits), work on a
branch, run `bash engine/tools/smoke.sh` (CI runs this on Ubuntu), add a dated line to
`engine/MANIFEST` [changes], and merge. `CONTRIBUTING.md` has the full path, including how to add a jurisdiction;
`SECURITY.md` says how to report a vulnerability; `CODE_OF_CONDUCT.md` applies to everyone taking part. CI also
audits the pinned dependencies (`npm audit`) and publishes a CycloneDX SBOM; Dependabot proposes updates weekly.

## Supported platforms
| | Supported |
|---|---|
| Surfaces | Kit explorer (browser), `bin/studio` CLI; optional Agent SDK host (`stylematic/`) |
| Operating systems | macOS and Linux; Windows through WSL. CI runs Ubuntu. |
| Runtimes | Node 20 or later; Python 3.9 or later (standard library only) |
| Automated browser | Chromium (Playwright, pinned). Safari, Firefox and Edge are manual checks in the handover |
| Built sites | Static HTML and one CSS file; any static host that can send headers (Netlify, Cloudflare Pages, Vercel, nginx, Apache) |

## Images
None in the kit. Captures, roughs, boards, renders and stock photos live in each project's `out/` and `images/` and
are never packed. The self-test draws its one fixture photo at run time.

## Licence
Code is under the Apache License 2.0 (`LICENSE`); prompts, rules, reference text and agent text are under
Creative Commons Attribution 4.0 (`LICENSE-CONTENT`). `NOTICE` says which folders fall under which, and covers
third-party sources.
