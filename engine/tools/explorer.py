#!/usr/bin/env python3
"""Build and optionally serve the kit explorer: a static catalog of primitives,
the technique library, catalogue seeds, stages and tools.

Usage:
  python3 tools/explorer.py --build
  python3 tools/explorer.py --serve [--port 8765]
  python3 tools/explorer.py --serve --no-build
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import J, die  # noqa: E402

ROOT = Path(J())
EXP = ROOT / "explorer"
CSS = EXP / "css"
JS = EXP / "js"
PRIM = ROOT / "primitives" / "primitives.css"
LIB = ROOT / "ref" / "library.md"
CAT = ROOT / "ref" / "catalogue.json"
# Source chrome lives beside generated HTML; copied on each build.
SRC_CSS = EXP / "css" / "explorer.css"
SRC_JS = EXP / "js" / "explorer.js"

NAV = [
    ("/", "Overview"),
    ("/primitives.html", "Primitives"),
    ("/library.html", "Technique library"),
    ("/catalogue.html", "Catalogue seeds"),
    ("/pipeline.html", "Stages & agents"),
    ("/tools.html", "Tools"),
]

STAGES = [
    ("S0", "Brief", "Account lead gathers goals, markets and budgets.", "—"),
    ("S1", "Research", "Inspiration scout (sweep A) then researcher.", "inspiration-scout, researcher"),
    ("S2", "Content", "Content strategist: sitemap and IA.", "content-strategist"),
    ("S3", "Structure", "Sweep B + layout designer concepts.", "inspiration-scout, layout-designer"),
    ("S4", "Direction", "Sweep C + art director directions and tokens.", "inspiration-scout, art-director"),
    ("S5", "Copy", "Copywriter on the key page.", "copywriter"),
    ("S6", "Comps", "Comp designer.", "comp-designer"),
    ("S7", "System", "Systems designer: specimen + DESIGN.md.", "systems-designer"),
    ("S8", "Production", "Copy batch + production designer.", "copywriter, production-designer"),
    ("S9", "Package", "Packaging after last G8 approval.", "—"),
    ("S10", "Retro", "Studio director after packaging.", "studio-director"),
]

TOOLS = [
    ("pass.py", "Craft checks (a11y, slop, copy, stress, keyboard, motion)."),
    ("build.py", "Static pages + site.css from JSON and partials."),
    ("refs.py", "Library gaps and reference checks for sweeps."),
    ("uniq.py", "Uniqueness vs studio history and AI defaults."),
    ("designmd.py", "Nine-section DESIGN.md export."),
    ("milestone.py", "Gate canvas frames and publish list."),
    ("policy.py / comply.py", "Jurisdiction requirements and site compliance."),
    ("gate.py", "Ready packets, decide, status, checklist."),
    ("setup.sh", "Pinned axe-core, playwright, fonts into KIT_CACHE."),
]


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def shell(title: str, current: str, body: str, extra_head: str = "") -> str:
    links = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == current else ""
        links.append(f'<a class="nav" href="{esc(href)}"{cur}>{esc(label)}</a>')
    nav = "\n          ".join(links)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)} · Kit explorer</title>
  <link rel="stylesheet" href="/css/primitives.css">
  <link rel="stylesheet" href="/css/explorer.css">
  {extra_head}
</head>
<body>
  <div class="shell">
    <aside class="rail">
      <a class="brand" href="/">Never-ending design kit</a>
      <h1>Explorer</h1>
      <nav aria-label="Explorer">
          {nav}
      </nav>
      <p class="meta">Static catalog of kit pieces. Project specimens still build at S7 under <code>out/site/specimen.html</code>.</p>
    </aside>
    <main class="main">
{body}
    </main>
  </div>
  <script src="/js/explorer.js" defer></script>
</body>
</html>
"""


def parse_library(md: str) -> list[dict]:
    sections: list[dict] = []
    parts = re.split(r"(?m)^## ", md)
    for part in parts[1:]:
        lines = part.strip().splitlines()
        if not lines:
            continue
        heading = lines[0].strip()
        body = "\n".join(lines[1:]).strip()
        m = re.match(r"^(\d+)\.\s+(.*)$", heading)
        if not m:
            continue
        num, title = m.group(1), m.group(2)
        rows = []
        table = re.search(
            r"\|([^\n]+)\|\n\|[-| :\t]+\|\n((?:\|.*\|\n?)+)",
            body,
        )
        if table:
            headers = [h.strip() for h in table.group(1).split("|") if h.strip()]
            for line in table.group(2).strip().splitlines():
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) >= 2:
                    rows.append(cells)
        else:
            headers = []
        blurb = ""
        for line in body.splitlines():
            t = line.strip()
            if t and not t.startswith("|") and not t.startswith("#"):
                blurb = t
                break
        bullets = []
        if not rows:
            for line in body.splitlines():
                t = line.strip()
                if t.startswith("- "):
                    bullets.append(t[2:].strip())
        sections.append(
            {
                "num": num,
                "title": title,
                "blurb": blurb,
                "headers": headers,
                "rows": rows,
                "bullets": bullets,
            }
        )
    return sections


def page_index() -> str:
    body = """
      <header>
        <p class="eyebrow">Kit surface</p>
        <h2>Browse the kit like a living catalog</h2>
        <p class="lede">A Carbon- or Storybook-shaped explorer, built as static HTML inside the engine: layout primitives, the starter technique library, catalogue seeds, stage agents and tools. No React shell.</p>
      </header>
      <div class="tile-grid">
        <a class="tile" href="/primitives.html"><strong>Primitives</strong><span>Live stack, grid, cover, frame and switcher demos from <code>engine/primitives/</code>.</span></a>
        <a class="tile" href="/library.html"><strong>Technique library</strong><span>Searchable rows from <code>ref/library.md</code>, rebuilt when you run the explorer.</span></a>
        <a class="tile" href="/catalogue.html"><strong>Catalogue seeds</strong><span>Page forms, grids, type classes and motions from <code>catalogue.json</code>.</span></a>
        <a class="tile" href="/pipeline.html"><strong>Stages &amp; agents</strong><span>S0–S10 map and which role agent runs each stage.</span></a>
        <a class="tile" href="/tools.html"><strong>Tools</strong><span>Engine scripts called via <code>studio tool</code>.</span></a>
      </div>
"""
    return shell("Overview", "/", body)


def page_primitives() -> str:
    body = """
      <header>
        <p class="eyebrow">Layout only</p>
        <h2>Primitives</h2>
        <p class="lede">Every Layout building blocks shipped in <code>primitives.css</code>. Colour and type belong to each project’s tokens; here they sit on the explorer’s chrome so you can see structure.</p>
      </header>

      <section class="section" id="stack">
        <h3>stack <span class="pill-count">.k-stack</span></h3>
        <p class="hint">Vertical flow with consistent gap. Template: <code>primitives/stack.html</code>.</p>
        <p class="demo-label">demo</p>
        <div class="demo">
          <section class="k-stack" aria-label="Stack demo">
            <div class="swatch">One</div>
            <div class="swatch">Two</div>
            <div class="swatch">Three</div>
          </section>
        </div>
      </section>

      <section class="section" id="grid">
        <h3>grid <span class="pill-count">.k-grid</span></h3>
        <p class="hint">Intrinsic columns via <code>--k-grid-min</code>. Template: <code>primitives/grid.html</code>.</p>
        <p class="demo-label">demo</p>
        <div class="demo">
          <section class="k-grid" aria-label="Grid demo">
            <div class="swatch">A</div>
            <div class="swatch">B</div>
            <div class="swatch">C</div>
            <div class="swatch">D</div>
          </section>
        </div>
      </section>

      <section class="section" id="switcher">
        <h3>switcher <span class="pill-count">.k-switcher</span></h3>
        <p class="hint">Row until the measure breaks, then stack. Template: <code>primitives/switcher.html</code>.</p>
        <p class="demo-label">demo · resize the window</p>
        <div class="demo">
          <section class="k-switcher" aria-label="Switcher demo">
            <div class="swatch">Primary</div>
            <div class="swatch">Secondary</div>
          </section>
        </div>
      </section>

      <section class="section" id="cover">
        <h3>cover <span class="pill-count">.k-cover</span></h3>
        <p class="hint">Min-block cover with a centred band. Template: <code>primitives/cover.html</code>.</p>
        <p class="demo-label">demo</p>
        <div class="demo">
          <section class="k-cover" aria-label="Cover demo" style="--k-cover-min:12rem">
            <div class="k-cover-centre swatch">Cover centre</div>
          </section>
        </div>
      </section>

      <section class="section" id="frame">
        <h3>frame <span class="pill-count">.k-frame</span></h3>
        <p class="hint">Aspect-ratio media frame. Template: <code>primitives/frame.html</code>.</p>
        <p class="demo-label">demo</p>
        <div class="demo">
          <section class="k-frame" aria-label="Frame demo">16∶9 frame</section>
        </div>
      </section>

      <section class="section" id="consent">
        <h3>consent banner</h3>
        <p class="hint">Behaviour and markup live in <code>primitives/consent.js</code>, <code>consent.css</code>, <code>consent.json</code>. Built into tracking sites by <code>build.py</code>; open those files for the full component.</p>
      </section>
"""
    return shell("Primitives", "/primitives.html", body)


def page_library(sections: list[dict]) -> str:
    chips = []
    blocks = []
    for s in sections:
        sid = f"s{s['num']}"
        chips.append(f'<a href="#{esc(sid)}">{esc(s["num"])}. {esc(s["title"])}</a>')
        if s["rows"] and s["headers"]:
            head = "".join(f"<th>{esc(h)}</th>" for h in s["headers"])
            body_rows = []
            for cells in s["rows"]:
                while len(cells) < len(s["headers"]):
                    cells.append("")
                hay = " ".join(cells)
                tds = "".join(f"<td>{esc(c)}</td>" for c in cells[: len(s["headers"])])
                body_rows.append(
                    f'<tr data-filter-row="{esc(hay)}">{tds}</tr>'
                )
            table = f"""
        <div class="table-wrap">
          <table class="spec">
            <thead><tr>{head}</tr></thead>
            <tbody>
              {''.join(body_rows)}
            </tbody>
          </table>
        </div>"""
        elif s.get("bullets"):
            items = "".join(
                f'<tr data-filter-row="{esc(b)}"><td>{esc(b)}</td></tr>' for b in s["bullets"]
            )
            table = f"""
        <div class="table-wrap">
          <table class="spec">
            <thead><tr><th>Note</th></tr></thead>
            <tbody>{items}</tbody>
          </table>
        </div>"""
        else:
            table = "<p class=\"hint\">No technique table in this section (links or notes only). See <code>ref/library.md</code>.</p>"
        blurb = f'<p class="hint">{esc(s["blurb"])}</p>' if s["blurb"] else ""
        count = len(s["rows"]) or len(s.get("bullets") or [])
        blocks.append(
            f"""
      <section class="section" id="{esc(sid)}">
        <h3>{esc(s["num"])}. {esc(s["title"])} <span class="pill-count">{count}</span></h3>
        {blurb}
        {table}
      </section>"""
        )
    body = f"""
      <header>
        <p class="eyebrow">Starter library</p>
        <h2>Technique library</h2>
        <p class="lede">Generated from <code>engine/ref/library.md</code>. Filter across every row. Studio-specific rows stay in <code>studio/library.md</code> and are not merged here.</p>
      </header>
      <div class="toolbar">
        <label class="mono" for="q">Filter</label>
        <input id="q" type="search" data-filter placeholder="Technique, source, or use-when…" autocomplete="off">
      </div>
      <p class="hint" data-filter-empty hidden>No rows match.</p>
      <div class="chips">
        {''.join(chips)}
      </div>
      {''.join(blocks)}
"""
    return shell("Technique library", "/library.html", body)


def page_catalogue(data: dict) -> str:
    skip = {"_about"}
    blocks = []
    for key, val in data.items():
        if key in skip:
            continue
        if isinstance(val, list):
            rows = "".join(
                f'<tr data-filter-row="{esc(str(item))}"><td>{esc(str(item))}</td></tr>'
                for item in val
            )
            blocks.append(
                f"""
      <section class="section" id="{esc(key)}">
        <h3>{esc(key.replace('_', ' '))} <span class="pill-count">{len(val)}</span></h3>
        <div class="table-wrap">
          <table class="spec">
            <thead><tr><th>Seed</th></tr></thead>
            <tbody>{rows}</tbody>
          </table>
        </div>
      </section>"""
            )
    about = data.get("_about", "")
    about_html = f'<p class="lede">{esc(str(about))}</p>' if about else ""
    body = f"""
      <header>
        <p class="eyebrow">Seeds</p>
        <h2>Catalogue</h2>
        {about_html or '<p class="lede">Option lists that <code>seed.py</code> draws from when a stage needs named forms.</p>'}
      </header>
      <div class="toolbar">
        <label class="mono" for="q">Filter</label>
        <input id="q" type="search" data-filter placeholder="Filter seeds…" autocomplete="off">
      </div>
      <p class="hint" data-filter-empty hidden>No seeds match.</p>
      {''.join(blocks)}
"""
    return shell("Catalogue seeds", "/catalogue.html", body)


def page_pipeline() -> str:
    stages = []
    for sid, name, blurb, agents in STAGES:
        stages.append(
            f"""
        <article class="stage">
          <div class="id">{esc(sid)}</div>
          <div>
            <h3>{esc(name)}</h3>
            <p>{esc(blurb)} Agents: <span class="mono">{esc(agents)}</span></p>
          </div>
        </article>"""
        )
    body = f"""
      <header>
        <p class="eyebrow">Pipeline</p>
        <h2>Stages and agents</h2>
        <p class="lede">Ten stages, each ending at a creative-director gate. Choice stages run parallel options. Prompts live in <code>engine/prompts/</code>; Claude Code role files in <code>agents/</code>.</p>
      </header>
      <div class="stage-list">
        {''.join(stages)}
      </div>
"""
    return shell("Stages & agents", "/pipeline.html", body)


def page_tools() -> str:
    rows = "".join(
        f"<tr><td><code>{esc(name)}</code></td><td>{esc(desc)}</td></tr>"
        for name, desc in TOOLS
    )
    body = f"""
      <header>
        <p class="eyebrow">Engine</p>
        <h2>Tools</h2>
        <p class="lede">Call via <code>studio tool &lt;name&gt;</code>. Full list is in <code>engine/MANIFEST</code> [tools].</p>
      </header>
      <div class="table-wrap">
        <table class="spec">
          <thead><tr><th>Tool</th><th>Role</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
"""
    return shell("Tools", "/tools.html", body)


def build() -> None:
    if not LIB.is_file():
        die(f"missing {LIB}")
    if not CAT.is_file():
        die(f"missing {CAT}")
    if not PRIM.is_file():
        die(f"missing {PRIM}")
    CSS.mkdir(parents=True, exist_ok=True)
    JS.mkdir(parents=True, exist_ok=True)
    if not SRC_CSS.is_file():
        die(f"missing {SRC_CSS}")
    if not SRC_JS.is_file():
        die(f"missing {SRC_JS}")
    # Copy layout primitives into explorer css/ so /css/primitives.css is self-contained.
    (CSS / "primitives.css").write_text(PRIM.read_text(encoding="utf-8"), encoding="utf-8")

    sections = parse_library(LIB.read_text(encoding="utf-8"))
    catalogue = json.loads(CAT.read_text(encoding="utf-8"))

    pages = {
        "index.html": page_index(),
        "primitives.html": page_primitives(),
        "library.html": page_library(sections),
        "catalogue.html": page_catalogue(catalogue),
        "pipeline.html": page_pipeline(),
        "tools.html": page_tools(),
    }
    for name, content in pages.items():
        (EXP / name).write_text(content, encoding="utf-8")
    print(
        f"explorer: wrote {len(pages)} pages · {len(sections)} library sections · "
        f"{sum(1 for k, v in catalogue.items() if k != '_about' and isinstance(v, list))} catalogue lists"
    )


def serve(port: int) -> None:
    os.chdir(EXP)

    class Handler(SimpleHTTPRequestHandler):
        def log_message(self, fmt: str, *args) -> None:
            sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"explorer: http://127.0.0.1:{port}/  (Ctrl+C to stop)")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("explorer: stopped")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Build/serve the kit explorer")
    p.add_argument("--build", action="store_true", help="Regenerate explorer HTML")
    p.add_argument("--serve", action="store_true", help="Serve explorer on localhost")
    p.add_argument("--no-build", action="store_true", help="With --serve, skip rebuild")
    p.add_argument("--port", type=int, default=8765)
    args = p.parse_args(argv)

    if not args.build and not args.serve:
        args.build = True

    if args.build or (args.serve and not args.no_build):
        build()
    if args.serve:
        if not (EXP / "index.html").is_file():
            die("explorer: index.html missing; run with --build")
        serve(args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
