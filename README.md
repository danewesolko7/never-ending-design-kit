# Never-ending design kit

A local product for shipping WCAG-compliant public front-ends. The kit explorer is the main screen: set AA or AAA controls, browse the component catalog, and check market rules. The studio engine then takes a project from brief to package under creative-director checkpoints.

**Who it is for.** Local government and civic agencies that need compliant sites faster, on the path to public-sector accessibility duties through 2028, including nearer duties such as ADA Title II and the EU Accessibility Act. The kit is not legal advice. It makes pages, contrast, and market rules checkable so counsel can review drafts.

**Where we are (December 2026).** The explorer catalog is usable. Controls covers civic presets, markets, AA and AAA contrast gates, and an exportable brief. Components holds 453 components, from atoms through pages. Each component has its own page, and each Components page includes the full component menu, with the current component marked. Compliance lists 34 jurisdictions as data. The studio pipeline and craft checks remain the build path. Every project starts from the same clean kit. `main` is the kit, and git keeps its history.

**Direction.** The product runs on your machine: the explorer in a browser, and `bin/studio` from a shell.

The repository is https://github.com/danewesolko7/never-ending-design-kit.

Origin: Dane Wesolko’s [automated front-end style guide](https://danewesolko.medium.com/automated-front-end-style-guide-design-328e888557da) idea, turned into a runnable studio.

## Run locally

Needs Node 20 or later and Python 3.9 or later (standard library only). The first run needs the network once. Setup installs pinned tools (axe-core, Playwright and Chromium, fonts) into `$KIT_CACHE` (default `~/.cache/design-kit`).

```bash
git clone https://github.com/danewesolko7/never-ending-design-kit.git
cd never-ending-design-kit
export KIT_HOME="$PWD"
bash engine/tools/setup.sh
```

Create a studio workspace beside the engine if you do not have one yet:

```bash
cp -R studio.example studio   # once; keep studio/ in a private repo
mkdir -p projects
```

### Kit explorer

Static HTML and CSS. Open it in a browser. The rail is Controls, with Compliance under Controls, then Components.

1. **Controls** — civic presets (US local, California, EU public, UK public), language, site address, WCAG 2.2 AA or AAA, token colors with contrast gates, markets, a required-pages preview, and export of `brief.json`, `tokens.json`, `tokens.css`, and a pages checklist. The page shows whether the brief is ready, names failing colors beside the field, and keeps export locked until contrast and markets pass. After export, put `brief.json` and `tokens.json` in `projects/your-city/`, then run `bin/studio start your-city`, `bin/studio tool civic_site`, and `bin/studio tool build --all`. The built site is `projects/your-city/out/site/`.
2. **Compliance** — under Controls. 34 jurisdictions, consent modes, and laws as data for `policy.py` and `comply.py`.
3. **Components** — a landing page that introduces the catalog, then one page per component. There are 453 components in `engine/components/`, ordered as atoms, molecules, organisms, templates, and pages. The side navigation lists every component under Components, grouped by layer and group. Atoms, Molecules, Organisms, Templates, and Pages start open. The current component is marked, and its group starts open. Layer, group, and component names are visually distinct. With JavaScript, Find a component stays visible while that menu scrolls. Without JavaScript, the menu still lists every component, and Find stays hidden because filtering needs the browser.

Layout primitives stay in `engine/primitives/`. Studio stages and per-project specimens stay in the engine.

```bash
bin/studio explore                 # builds engine/explorer/ and serves http://127.0.0.1:8765/
bin/studio explore --port 9000
python3 engine/tools/explorer.py --build   # regenerate pages only
```

### Studio CLI

`bin/studio` drives the same engine from any shell: start a project, record decisions, run checks, build, and package.

| Command | Does |
|---|---|
| `bin/studio start <project>` | start or resume a project; prints stage and status |
| `bin/studio tool civic_site` | write the first civic pages from the project brief, when `pages/` is empty. Journeys include the question, check-answers, services, and fee patterns |
| `bin/studio paths` | print engine, studio, and current project paths |
| `bin/studio gate …` | gate ready, decide, status, checklist, reopen, or retro |
| `bin/studio tool <name> …` | run an engine tool (`pass`, `build`, `comply`, and others) |
| `bin/studio explore [--port N]` | open the kit explorer |

Roles in `agents/` cover studio stages, explorer visual design, information architecture, and kit, explorer, and release engineering. Stage prompts live under `engine/prompts/`. The CLI and explorer stand alone.

Stylematic (`stylematic/`) is an optional Agent SDK host over `bin/studio`. See `stylematic/README.md`. First run still needs `setup.sh`.

## Layers

| Folder | Holds | Changes |
|---|---|---|
| `engine/` | stage prompts, rules, reference library, primitives, components, explorer, tools, settings, pinned dependencies, adapters, fixtures | on a branch, with `bash engine/tools/smoke.sh` passing |
| `stylematic/` | optional Agent SDK host over `bin/studio` | with the engine |
| `bin/` | CLI launcher (`studio`) | with the engine |
| `agents/` | role notes for studio and explorer work | with the engine |
| `studio/` | one studio's taste, library, registry, history, and `studio.json` (private; ignored here) | at packaging, and when taste changes |
| `projects/` | one folder per project (ignored here) | during a project |

`KIT_HOME` is the workspace that holds `studio/` and `projects/`, usually the kit checkout root. The engine holds no studio or project value. `kitcheck.sh` fails on any name listed in `studio/studio.json` identifiers, and on colours in the text of `engine/ref/` or `engine/rules/`.

## Compliance

Every project names its markets in `brief.json` under `compliance`: codes such as `EU`, `DE`, `UK`, `US-CA`, `CA-QC`, `BR`, `ZA`, `AU`, `JP`, or `"all"` for all 34 markets in `engine/ref/compliance/jurisdictions.json`. The brief also names the sector, each outside service with its purpose and category, and what the site does with data. Explorer Controls can write that brief so `policy.py` sees the same shape.

- `policy.py` prints what the markets require: pages, topics each page must cover, features, and manual items.
- `comply.py --plan` fails a sitemap that leaves out a required page, such as a privacy notice, accessibility statement, cookie policy, privacy choices, legal notice, terms, returns, PAIA manual, or 404.
- `comply.py` checks the built site: required pages and their topics; footer links; the consent banner in a browser; forms; declared outside hosts; markup a strict Content Security Policy allows; `security.txt`; canonical links, favicon, `robots.txt`, and `sitemap.xml`.
- `build.py` adds the legal footer, the consent banner when the site tracks, and writes `_headers`, `security.txt`, `robots.txt`, and `sitemap.xml`. Right-to-left languages get `dir="rtl"`.
- Accessibility: axe-core at WCAG 2.2 AAA by default. Set `"wcag": "AA"` for the AA floor. Civic presets in Controls default to AA. The kit also checks 44px targets, focus, reduced motion, reflow at 320px, reading level, layout shift, and largest paint. See `engine/ref/compliance/wcag-levels.md`.
- Packaging stops while `comply.py` fails. `out/package/compliance/` holds the checklist, a data inventory, a WCAG 2.2 conformance report template, and headers for Netlify, Cloudflare Pages, nginx, Apache, and Vercel.

The kit checks that pages, links, and behaviour exist and work. Policy pages stay drafts until a lawyer approves them. `compliance.legal_review` stays `pending` until then.

## Inspiration

- `engine/ref/library.md` is the starter library: 132 techniques with public sources, grouped by section.
- `studio/library.md` holds the studio's own rows, added at packaging.
- Sweeps at research, structure, and direction use `refs.py --gaps` to name thin sections. New references go in the project's `references.jsonl`.
- `uniq.py` checks each option against the studio's past projects and against common tool defaults in `engine/ref/defaults.json`.
- `engine/ref/motion/` and `engine/ref/copy/` feed direction, copy, and system work. An optional 3D add-on is documented in `engine/ref/motion/threed.md`.
- `bin/studio browse` drives the pinned Chromium: open a page, hover, Tab, scroll, and snapshot it. Files stay in the project's `out/browse/`.

## Craft checks

`pass.py` measures every page at 1440, 768, 390, and 320: accessibility, widows, overlaps, targets, meta, headings, code standard, page weight, copy expansion, reading level, layout shift, and largest paint. It also checks:

- generated-looking UI, with the pinned impeccable detector, at 1440 and 390;
- copy tells, through `tells.py`;
- long words and a long email at 320px;
- WCAG text-spacing overrides at 390px;
- keyboard use: skip link first, every control reached, no trap, a visible ring, and the focused control never under a fixed bar;
- motion CSS: no transition on `all` or layout properties, and interface transitions at 500ms or less.

`designmd.py` exports the system as `DESIGN.md`. The package includes it.

## Changing the kit

Work on a branch, run `bash engine/tools/smoke.sh`, add a dated line under `[changes]` in `engine/MANIFEST`, and open a pull request. CI runs that smoke gate on Ubuntu. `CONTRIBUTING.md` has the full path, including how to add a jurisdiction. `SECURITY.md` says how to report a vulnerability. `CODE_OF_CONDUCT.md` applies to everyone taking part. CI also audits pinned dependencies and publishes a CycloneDX SBOM. Dependabot proposes updates weekly. `bash engine/tools/selftest.sh` is the full studio suite for local engine work.

## Supported platforms

| | Supported |
|---|---|
| Surfaces | Kit explorer in a browser, and the `bin/studio` CLI. Stylematic is optional. |
| Operating systems | macOS and Linux; Windows through WSL. CI runs Ubuntu. |
| Runtimes | Node 20 or later; Python 3.9 or later, standard library only |
| Automated browser | Chromium, through pinned Playwright. Safari, Firefox, and Edge are manual checks at handover. |
| Built sites | Static HTML and one CSS file, on a host that can send headers: Netlify, Cloudflare Pages, Vercel, nginx, or Apache |

## Images

The kit ships with no images. Captures, roughs, boards, renders, and stock photos live in each project's `out/` and `images/` and are never packed. The self-test draws its fixture photo at run time.

## Licence

Code is under the Apache License 2.0 (`LICENSE`). Prompts, rules, reference text, and agent text are under Creative Commons Attribution 4.0 (`LICENSE-CONTENT`). `NOTICE` says which folders fall under which licence, and covers third-party sources.
