#!/usr/bin/env python3
"""Build and optionally serve the kit explorer: a static catalog of primitives,
components (atomic design), jurisdictions, the technique library, catalogue seeds, stages and tools.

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
FIX = ROOT / "fixtures" / "sample"
FIX_TOKENS = FIX / "tokens.json"
FIX_BRIEF = FIX / "brief.json"
FIX_SPECIMEN = FIX / "pages" / "specimen.json"
TOKENS = FIX_TOKENS
CONSENT_JSON = ROOT / "primitives" / "consent.json"
CONSENT_CSS = ROOT / "primitives" / "consent.css"
CONSENT_JS = ROOT / "primitives" / "consent.js"
WCAG22 = ROOT / "ref" / "compliance" / "wcag22.json"
JURISDICTIONS = ROOT / "ref" / "compliance" / "jurisdictions.json"
COMPONENTS = ROOT / "components"
COMPONENTS_CSS = COMPONENTS / "components.css"
COMPONENTS_CATALOG = COMPONENTS / "catalog.json"
# Source chrome lives beside generated HTML; copied on each build.
SRC_CSS = EXP / "css" / "explorer.css"
SRC_JS = EXP / "js" / "explorer.js"

NAV = [
    ("/", "Overview"),
    ("/controls.html", "Controls"),
    ("/primitives.html", "Primitives"),
    ("/components.html", "Components"),
    ("/specimen.html", "Specimen plate"),
    ("/tokens.html", "Fixture tokens"),
    ("/consent.html", "Consent banner"),
    ("/jurisdictions.html", "Jurisdictions"),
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


def components_section(current: str) -> bool:
    return current == "/components.html" or current.startswith("/components-")


def shell(title: str, current: str, body: str, extra_head: str = "", subnav: str = "") -> str:
    links = []
    for href, label in NAV:
        # Components parent is current when any components-* page is open
        if href == "/components.html" and components_section(current):
            cur = ' aria-current="page"' if current == "/components.html" else ' aria-current="true"'
        else:
            cur = ' aria-current="page"' if href == current else ""
        links.append(f'<a class="nav" href="{esc(href)}"{cur}>{esc(label)}</a>')
        if href == "/components.html" and components_section(current) and subnav:
            links.append(subnav)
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
      <p class="meta">Kit catalog + controls. Set WCAG AA/AAA on Controls; projects store it as brief.json <code>wcag</code>. Specimens still build per project at S7.</p>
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
        <p class="lede">A Carbon-shaped explorer, built as static HTML inside the engine: kit controls (including WCAG AA/AAA), layout primitives, an atomic components catalog, a sample S7 specimen plate, the starter technique library, catalogue seeds, stage agents and tools. No React shell.</p>
      </header>
      <div class="tile-grid">
        <a class="tile" href="/controls.html"><strong>Controls</strong><span>Customize kit output targets — start with WCAG 2.2 AA vs AAA. Projects write <code>brief.json</code> <code>wcag</code>.</span></a>
        <a class="tile" href="/primitives.html"><strong>Primitives</strong><span>Live stack, grid, cover, frame and switcher demos from <code>engine/primitives/</code>.</span></a>
        <a class="tile" href="/components.html"><strong>Components</strong><span>Atomic IA — atoms → molecules → organisms → templates → pages, with grouped navigation.</span></a>
        <a class="tile" href="/specimen.html"><strong>Specimen plate</strong><span>Fixture tokens and component states — the shape of S7’s living style guide, from <code>fixtures/sample/</code>.</span></a>
        <a class="tile" href="/tokens.html"><strong>Fixture tokens</strong><span>Colour, type and space from the sample project’s <code>tokens.json</code> (what S7 locks in).</span></a>
        <a class="tile" href="/consent.html"><strong>Consent banner</strong><span>Interactive kit consent primitive: equal reject/accept, category choices.</span></a>
        <a class="tile" href="/jurisdictions.html"><strong>Jurisdictions</strong><span>Markets, consent modes and laws from <code>ref/compliance/jurisdictions.json</code>.</span></a>
        <a class="tile" href="/library.html"><strong>Technique library</strong><span>Searchable rows from <code>ref/library.md</code>, rebuilt when you run the explorer.</span></a>
        <a class="tile" href="/catalogue.html"><strong>Catalogue seeds</strong><span>Page forms, grids, type classes and motions from <code>catalogue.json</code>.</span></a>
        <a class="tile" href="/pipeline.html"><strong>Stages &amp; agents</strong><span>S0–S10 map and which role agent runs each stage.</span></a>
        <a class="tile" href="/tools.html"><strong>Tools</strong><span>Engine scripts called via <code>studio tool</code>.</span></a>
      </div>
"""
    return shell("Overview", "/", body)


def _lum(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    h = h[:6]
    try:
        c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    except ValueError:
        return 0.0
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def _contrast_ink(bg: str, ink: str, paper: str) -> str:
    """Pick ink or paper for readable text on a swatch."""
    try:
        return ink if abs(_lum(bg) - _lum(ink)) >= abs(_lum(bg) - _lum(paper)) else paper
    except Exception:
        return ink


def page_specimen(tokens: dict, brief: dict, specimen: dict) -> str:
    """Design-system plate from fixtures/sample — what S7 specimen output looks like."""
    site = brief.get("site_name") or "Sample fixture"
    col = tokens.get("color") or {}
    ty = tokens.get("type") or {}
    paper = col.get("paper") or "#ffffff"
    ink = col.get("ink") or "#000000"

    # Scoped project tokens on the plate (mirrors build.py --c-* / state naming).
    var_parts = [f"--c-{esc(k)}:{esc(str(v))}" for k, v in col.items()]
    faces = ty.get("faces") or []
    if faces:
        fam = faces[0].get("family") or "Public Sans"
        alt = faces[0].get("alternate") or "sans-serif"
        var_parts.append(f"--f-body:'{esc(fam)}','{esc(alt)}',sans-serif")
    for i, px in enumerate(ty.get("scale") or [], start=1):
        var_parts.append(f"--t-{i}:{int(px)}px")
    for i, px in enumerate(tokens.get("space") or [], start=1):
        var_parts.append(f"--s-{i}:{int(px)}px")
    for i, px in enumerate(tokens.get("radius") or [], start=1):
        var_parts.append(f"--r-{i}:{int(px)}px")
    for state_name, props in (tokens.get("states") or {}).items():
        if isinstance(props, dict):
            for prop, val in props.items():
                var_parts.append(f"--state-{esc(state_name)}-{esc(prop)}:{esc(str(val))}")
    motion = tokens.get("motion") or {}
    for i, ms in enumerate(motion.get("durations") or [], start=1):
        var_parts.append(f"--dur-{i}:{int(ms)}ms")
    if motion.get("easing"):
        var_parts.append(f"--ease:{esc(str(motion['easing']))}")
    plate_vars = ";".join(var_parts)

    swatches = []
    for role, hexv in col.items():
        fg = _contrast_ink(str(hexv), ink, paper)
        swatches.append(
            f"""
          <div class="plate-swatch" style="background:{esc(str(hexv))};color:{esc(fg)}">
            <span class="plate-swatch-role">{esc(role)}</span>
            <span class="plate-swatch-hex mono">{esc(str(hexv))}</span>
          </div>"""
        )

    type_rows = []
    for role, meta in (ty.get("roles") or {}).items():
        size = meta.get("size", "")
        weight = meta.get("weight", "")
        line = meta.get("line", "")
        style_bits = []
        if size != "":
            if isinstance(size, (int, float)) or str(size).isdigit():
                style_bits.append(f"font-size:{int(size)}px")
            else:
                style_bits.append(f"font-size:{esc(str(size))}")
        if weight != "":
            style_bits.append(f"font-weight:{esc(str(weight))}")
        if line != "":
            style_bits.append(f"line-height:{esc(str(line))}")
        sample = {
            "h1": "Branch title",
            "h2": "Section head",
            "body": "Body copy sits on the reading measure.",
            "lede": "A short lede under the title.",
        }.get(role, role)
        meta_bits = [esc(role)]
        if size != "":
            meta_bits.append(f"size {esc(str(size))}")
        if weight != "":
            meta_bits.append(f"weight {esc(str(weight))}")
        if line != "":
            meta_bits.append(f"line {esc(str(line))}")
        type_rows.append(
            f"""
          <div class="plate-type-row">
            <p class="plate-type-meta mono">{" · ".join(meta_bits)}</p>
            <p class="plate-type-sample" style="{';'.join(style_bits)}">{esc(sample)}</p>
          </div>"""
        )

    scale = ty.get("scale") or []
    scale_html = "".join(
        f'<span class="plate-chip mono">--t-{i}: {int(px)}px</span>'
        for i, px in enumerate(scale, start=1)
    )

    space = tokens.get("space") or []
    space_bars = "".join(
        f"""
          <div class="plate-space-row">
            <span class="mono">--s-{i}</span>
            <span class="plate-space-bar" style="width:{int(px)}px"></span>
            <span class="mono">{int(px)}px</span>
          </div>"""
        for i, px in enumerate(space, start=1)
    )

    radii = tokens.get("radius") or []
    radius_html = "".join(
        f"""
          <div class="plate-radius-chip" style="border-radius:{int(px)}px">
            <span class="mono">--r-{i}</span>
            <span>{int(px)}px</span>
          </div>"""
        for i, px in enumerate(radii, start=1)
    )

    states = tokens.get("states") or {}
    state_rows = []
    for name, props in states.items():
        if isinstance(props, dict):
            detail = ", ".join(f"{k} {v}" for k, v in props.items())
        else:
            detail = str(props)
        state_rows.append(
            f"<tr><td><code>{esc(name)}</code></td><td class=\"mono\">{esc(detail)}</td></tr>"
        )

    durs = motion.get("durations") or []
    dur_txt = ", ".join(f"{int(d)}ms" for d in durs) if durs else "—"
    easing = motion.get("easing") or "—"
    reduced = motion.get("reduced") or "—"
    bps = tokens.get("breakpoints") or []
    bp_txt = ", ".join(str(int(b)) for b in bps) if bps else "—"

    face_bits = []
    for f in faces:
        face_bits.append(
            f'<li><strong>{esc(f.get("family") or "?")}</strong> · {esc(f.get("role") or "")} · '
            f'{esc(f.get("licence") or "")} · fallback {esc(f.get("alternate") or "sans-serif")}</li>'
        )

    # Specimen concept from pages/specimen.json (components + band), not a full site build.
    sections = specimen.get("sections") or []
    specimen_blocks = []
    for sec in sections:
        text = sec.get("text") or {}
        variant = sec.get("variant") or ""
        band_cls = " plate-band" if variant == "band" else ""
        bits = []
        if text.get("h1"):
            bits.append(f'<h3 class="plate-spec-h1">{esc(text["h1"])}</h3>')
        if text.get("h2"):
            bits.append(f'<h4 class="plate-spec-h2">{esc(text["h2"])}</h4>')
        if text.get("body"):
            bits.append(f'<p>{esc(text["body"])}</p>')
        for link in text.get("link") or []:
            label, _, href = str(link).partition(" | ")
            href = href.strip() or "#"
            bits.append(
                f'<p class="plate-links"><a class="plate-link" href="{esc(href)}">{esc(label.strip())}</a>'
                f'<span class="plate-link-state" data-state="hover">hover</span>'
                f'<span class="plate-link-state" data-state="focus">focus</span></p>'
            )
        items = text.get("list") or []
        if items:
            lis = "".join(f"<li>{esc(item)}</li>" for item in items)
            bits.append(f'<ul class="plate-list">{lis}</ul>')
        if sec.get("images"):
            bits.append(
                '<figure class="plate-figure" aria-label="Image slot">'
                '<div class="plate-figure-frame">figure · hero slot</div>'
                "<figcaption class=\"mono\">images[] from specimen.json</figcaption>"
                "</figure>"
            )
        specimen_blocks.append(
            f'<div class="plate-spec-block{band_cls}" id="plate-{esc(sec.get("id") or "")}">'
            f'{"".join(bits)}</div>'
        )

    meta_title = (specimen.get("meta") or {}).get("title") or f"Specimen: {site}"
    meta_desc = (specimen.get("meta") or {}).get("description") or ""

    body = f"""
      <header>
        <p class="eyebrow">S7 living style guide</p>
        <h2>Specimen plate</h2>
        <p class="lede">What the systems stage publishes: tokens as a readable plate, then every component state on one page. Built from <code>fixtures/sample/tokens.json</code> and <code>pages/specimen.json</code> — the same shape as a project’s <code>out/site/specimen.html</code>, kept static inside the explorer.</p>
      </header>

      <p class="hint">Fixture project: <strong>{esc(site)}</strong>. Plate title: {esc(meta_title)}. {esc(meta_desc)}</p>

      <div class="plate" style="{plate_vars}">
        <header class="plate-mast">
          <p class="plate-kicker mono">fixtures/sample</p>
          <h3 class="plate-title">{esc(site)}</h3>
          <p class="plate-sub">Design-system plate · colour, type, space, states, then specimen components</p>
        </header>

        <section class="plate-section" id="colour" aria-labelledby="colour-h">
          <h4 id="colour-h">Colour roles</h4>
          <p class="hint">CSS custom properties as <code>var(--c-ROLE)</code> after <code>build.py</code> (ROLE is the token key).</p>
          <div class="plate-swatches">
            {"".join(swatches)}
          </div>
        </section>

        <section class="plate-section" id="type" aria-labelledby="type-h">
          <h4 id="type-h">Typography</h4>
          <ul class="plate-faces">
            {"".join(face_bits) or "<li>No faces in tokens.</li>"}
          </ul>
          <div class="plate-chips">{scale_html}</div>
          <div class="plate-type">
            {"".join(type_rows)}
          </div>
        </section>

        <section class="plate-section" id="space" aria-labelledby="space-h">
          <h4 id="space-h">Space and radius</h4>
          <div class="plate-space">
            {space_bars}
          </div>
          <div class="plate-radii">
            {radius_html}
          </div>
        </section>

        <section class="plate-section" id="states" aria-labelledby="states-h">
          <h4 id="states-h">States, motion, breakpoints</h4>
          <div class="table-wrap">
            <table class="spec">
              <thead><tr><th>State</th><th>Token</th></tr></thead>
              <tbody>
                {"".join(state_rows) or '<tr><td colspan="2">No states in tokens.</td></tr>'}
              </tbody>
            </table>
          </div>
          <dl class="plate-dl">
            <div><dt>Durations</dt><dd class="mono">{esc(dur_txt)}</dd></div>
            <div><dt>Easing</dt><dd class="mono">{esc(str(easing))}</dd></div>
            <div><dt>Reduced motion</dt><dd>{esc(str(reduced))}</dd></div>
            <div><dt>Breakpoints</dt><dd class="mono">{esc(bp_txt)}px</dd></div>
          </dl>
          <p class="demo-label">link states (token-driven)</p>
          <div class="plate-state-demo">
            <a class="plate-link" href="#components">Default link</a>
            <a class="plate-link is-hover" href="#components" tabindex="-1">Hover · underline {esc(str((states.get("hover") or {}).get("underline", "—")))}</a>
            <a class="plate-link is-focus" href="#components">Focus · ring {esc(str((states.get("focus") or {}).get("ring", "—")))}</a>
          </div>
        </section>

        <section class="plate-section" id="components" aria-labelledby="components-h">
          <h4 id="components-h">Specimen components</h4>
          <p class="hint">From <code>pages/specimen.json</code>: each component once, in its states — the page <code>pass.py --system</code> checks.</p>
          <div class="plate-specimen">
            {"".join(specimen_blocks)}
          </div>
        </section>
      </div>
"""
    return shell("Specimen plate", "/specimen.html", body)




def components_extra_head() -> str:
    return (
        '  <link rel="stylesheet" href="/css/components.css">\n'
        '  <script src="/js/components.js" defer></script>\n'
        '  <script src="/js/components-live.js" defer></script>\n'
    )


def components_subnav(current: str, catalog: dict) -> str:
    items = (catalog.get("ia") or {}).get("nav") or [
        {"href": "/components.html", "label": "Overview"},
        {"href": "/components-atoms.html", "label": "Atoms"},
        {"href": "/components-molecules.html", "label": "Molecules"},
        {"href": "/components-organisms.html", "label": "Organisms"},
        {"href": "/components-templates.html", "label": "Templates"},
        {"href": "/components-pages.html", "label": "Pages"},
    ]
    bits = ['<div class="subnav" role="group" aria-label="Atomic design">']
    for it in items:
        href = it.get("href") or "#"
        label = it.get("label") or href
        cur = ' aria-current="page"' if href == current else ""
        bits.append(f'<a class="subnav__link" href="{esc(href)}"{cur}>{esc(label)}</a>')
    bits.append("</div>")
    return "\n          ".join(bits)


def components_breadcrumb(parts: list[tuple[str, str]]) -> str:
    """parts: list of (href|'', label). Last is current."""
    lis = []
    for i, (href, label) in enumerate(parts):
        if i == len(parts) - 1 or not href:
            lis.append(f'<li><span aria-current="page">{esc(label)}</span></li>')
        else:
            lis.append(f'<li><a href="{esc(href)}">{esc(label)}</a></li>')
    return (
        '<nav class="crumb" aria-label="Breadcrumb"><ol class="k-breadcrumb">'
        + "".join(lis)
        + "</ol></nav>"
    )


def component_card(c: dict) -> str:
    cid = c.get("id") or ""
    name = c.get("name") or cid
    layer = c.get("layer") or ""
    status = c.get("status") or "draft"
    summary = c.get("summary") or ""
    tags = ", ".join(c.get("tags") or [])
    states = ", ".join(c.get("states") or [])
    carbon = c.get("carbon") or ""
    group = c.get("group") or ""
    group_label = c.get("group_label") or group
    files = c.get("files") or {}
    demo_rel = files.get("demo") or ""
    demo_html = ""
    if demo_rel:
        demo_path = COMPONENTS / demo_rel
        if demo_path.is_file():
            demo_html = demo_path.read_text(encoding="utf-8")
    more = ""
    if c.get("explorer"):
        more = (
            ' <a class="k-link" href="'
            + esc(c["explorer"])
            + '">Open full demo →</a>'
        )
    hay = esc(
        f"{cid} {name} {layer} {status} {summary} {tags} {states} {group} {group_label}".lower()
    )
    return "\n".join(
        [
            f'<article class="comp-card" data-comp-card data-layer="{esc(layer)}" data-group="{esc(group)}" data-filter-row="{hay}" id="{esc(cid)}">',
            '  <header class="comp-card__head">',
            f'    <p class="eyebrow">{esc(layer)} · {esc(group_label or "—")} · <span class="mono">{esc(status)}</span></p>',
            f'    <h3>{esc(name)} <span class="pill-count mono">{esc(cid)}</span></h3>',
            f'    <p class="hint">{esc(summary)}{more}</p>',
            f'    <p class="hint mono">states: {esc(states) or "—"} · tags: {esc(tags) or "—"}{(" · Carbon: " + esc(carbon)) if carbon else ""}</p>',
            "  </header>",
            '  <p class="demo-label">demo</p>',
            f'  <div class="demo k-comp-root">{demo_html}</div>',
            "</article>",
        ]
    )


def components_by_layer(catalog: dict, layer: str) -> list[dict]:
    comps = [c for c in (catalog.get("components") or []) if c.get("layer") == layer]
    return sorted(comps, key=lambda c: (c.get("order") or 999, c.get("name") or ""))


def render_grouped_components(catalog: dict, layer: str) -> str:
    groups_meta = catalog.get("groups") or {}
    order = (catalog.get("layer_groups") or {}).get(layer) or []
    comps = components_by_layer(catalog, layer)
    by_group: dict[str, list] = {}
    for c in comps:
        by_group.setdefault(c.get("group") or "_", []).append(c)
    parts = ['<div class="ia-toc"><p class="eyebrow">On this layer</p><ul>']
    for gid in order:
        meta = groups_meta.get(gid) or {}
        n = len(by_group.get(gid) or [])
        if not n:
            continue
        parts.append(
            f'<li><a href="#{esc(gid)}">{esc(meta.get("label") or gid)}</a> <span class="mono">({n})</span></li>'
        )
    parts.append("</ul></div>")
    for gid in order:
        items = by_group.get(gid) or []
        if not items:
            continue
        meta = groups_meta.get(gid) or {}
        parts.append(f'<section class="section ia-group" id="{esc(gid)}">')
        parts.append(f'<h3>{esc(meta.get("label") or gid)} <span class="pill-count">{len(items)}</span></h3>')
        if meta.get("summary"):
            parts.append(f'<p class="hint">{esc(meta["summary"])}</p>')
        parts.append('<div class="comp-grid">')
        parts.extend(component_card(c) for c in items)
        parts.append("</div></section>")
    # orphans
    for gid, items in by_group.items():
        if gid in order:
            continue
        parts.append(f'<section class="section ia-group" id="{esc(gid)}">')
        parts.append(f'<h3>{esc(gid)} <span class="pill-count">{len(items)}</span></h3>')
        parts.append('<div class="comp-grid">')
        parts.extend(component_card(c) for c in items)
        parts.append("</div></section>")
    return "\n".join(parts)


def page_components(catalog: dict) -> str:
    """Atomic design hub: layers, groups, and counts."""
    comps = catalog.get("components") or []
    layers = (catalog.get("ia") or {}).get("layers") or []
    counts = {"atom": 0, "molecule": 0, "organism": 0}
    for c in comps:
        counts[c.get("layer") or ""] = counts.get(c.get("layer") or "", 0) + 1
    cards = []
    for layer in layers:
        lid = layer.get("id") or ""
        n = counts.get(lid)
        n_html = f'<span class="pill-count">{n}</span>' if n is not None else ""
        cards.append(
            f'<a class="tile" href="{esc(layer.get("href") or "#")}"><strong>{esc(layer.get("label") or lid)}{n_html}</strong>'
            f'<span>{esc(layer.get("summary") or "")}</span></a>'
        )
    # group index
    groups = catalog.get("groups") or {}
    layer_groups = catalog.get("layer_groups") or {}
    group_rows = []
    for layer_id, gids in layer_groups.items():
        for gid in gids:
            g = groups.get(gid) or {}
            n = sum(1 for c in comps if c.get("group") == gid)
            href = {
                "atom": "/components-atoms.html",
                "molecule": "/components-molecules.html",
                "organism": "/components-organisms.html",
            }.get(layer_id, "/components.html")
            group_rows.append(
                f'<tr data-filter-row="{esc((g.get("label") or gid) + " " + layer_id)}">'
                f'<td><a href="{esc(href)}#{esc(gid)}">{esc(g.get("label") or gid)}</a></td>'
                f'<td class="mono">{esc(layer_id)}</td>'
                f'<td class="mono">{n}</td>'
                f'<td class="hint">{esc(g.get("summary") or "")}</td></tr>'
            )
    body = f"""
      {components_breadcrumb([("/", "Explorer"), ("", "Components")])}
      <header>
        <p class="eyebrow">Information architecture</p>
        <h2>Components</h2>
        <p class="lede">Atomic design navigation for the kit: <strong>atoms → molecules → organisms → templates → pages</strong>. Pick a layer in the rail, or jump a group below. UI is token-styled; layout primitives stay separate.</p>
        <p class="hint mono">Coverage: {len(catalog.get("carbon_core_targets") or [])} Carbon core targets · {len(comps)} kit entries · {len(groups)} groups.</p>
      </header>
      <div class="tile-grid ia-layers">
        {"".join(cards)}
      </div>
      <section class="section">
        <h3>Groups index</h3>
        <p class="hint">Groups nest under each atomic layer. Use the rail subnav to move between layers without losing place.</p>
        <div class="toolbar">
          <label class="mono" for="ia-q">Filter groups</label>
          <input id="ia-q" type="search" data-filter placeholder="form, navigation, shell…" autocomplete="off">
        </div>
        <div class="table-wrap">
          <table class="spec">
            <thead><tr><th>Group</th><th>Layer</th><th>Count</th><th>Role</th></tr></thead>
            <tbody>
              {"".join(group_rows)}
            </tbody>
          </table>
        </div>
      </section>
"""
    return shell(
        "Components",
        "/components.html",
        body,
        extra_head=components_extra_head(),
        subnav=components_subnav("/components.html", catalog),
    )


def page_components_layer(catalog: dict, layer: str, title: str, path: str, lede: str) -> str:
    comps = components_by_layer(catalog, layer)
    body = f"""
      {components_breadcrumb([("/", "Explorer"), ("/components.html", "Components"), ("", title)])}
      <header>
        <p class="eyebrow">Atomic design · {esc(layer)}</p>
        <h2>{esc(title)}</h2>
        <p class="lede">{lede}</p>
        <p class="hint mono"><span data-comp-count>{len(comps)}</span> components on this layer</p>
      </header>
      <div class="toolbar">
        <label class="mono" for="comp-q">Filter</label>
        <input id="comp-q" type="search" data-comp-filter placeholder="button, tabs, modal…" autocomplete="off">
      </div>
      <p class="hint" data-comp-empty hidden>No components match.</p>
      {render_grouped_components(catalog, layer)}
"""
    return shell(
        title,
        path,
        body,
        extra_head=components_extra_head(),
        subnav=components_subnav(path, catalog),
    )


def page_components_atoms(catalog: dict) -> str:
    return page_components_layer(
        catalog,
        "atom",
        "Atoms",
        "/components-atoms.html",
        "Smallest UI units. They do not compose other kit components — buttons, inputs, tags, feedback atoms.",
    )


def page_components_molecules(catalog: dict) -> str:
    return page_components_layer(
        catalog,
        "molecule",
        "Molecules",
        "/components-molecules.html",
        "Simple combinations of atoms — form fields, tabs, accordions, notifications, data tiles.",
    )


def page_components_organisms(catalog: dict) -> str:
    return page_components_layer(
        catalog,
        "organism",
        "Organisms",
        "/components-organisms.html",
        "Distinct sections of an interface — forms, modals, data tables, chrome and UI shell.",
    )


def page_components_templates(catalog: dict) -> str:
    body = f"""
      {components_breadcrumb([("/", "Explorer"), ("/components.html", "Components"), ("", "Templates")])}
      <header>
        <p class="eyebrow">Atomic design · templates</p>
        <h2>Templates</h2>
        <p class="lede">Page scaffolds before content is bound. In this kit, templates are <strong>layout primitives</strong> plus the <strong>S7 specimen plate</strong> structure — not separate React templates.</p>
      </header>
      <div class="tile-grid">
        <a class="tile" href="/primitives.html"><strong>Layout primitives</strong><span>stack, grid, cover, frame, switcher — structure without colour.</span></a>
        <a class="tile" href="/specimen.html"><strong>Specimen plate</strong><span>Living style-guide scaffold from fixtures/sample (S7 shape).</span></a>
        <a class="tile" href="/tokens.html"><strong>Fixture tokens</strong><span>The token sheet templates paint with.</span></a>
      </div>
"""
    return shell(
        "Templates",
        "/components-templates.html",
        body,
        extra_head=components_extra_head(),
        subnav=components_subnav("/components-templates.html", catalog),
    )


def page_components_pages(catalog: dict) -> str:
    body = f"""
      {components_breadcrumb([("/", "Explorer"), ("/components.html", "Components"), ("", "Pages")])}
      <header>
        <p class="eyebrow">Atomic design · pages</p>
        <h2>Pages</h2>
        <p class="lede">Built outcomes: catalogue page forms and the stage pipeline that produces real project pages from components + partials.</p>
      </header>
      <div class="tile-grid">
        <a class="tile" href="/catalogue.html"><strong>Catalogue seeds</strong><span>Page forms, grids and motions projects pick from.</span></a>
        <a class="tile" href="/pipeline.html"><strong>Stages &amp; agents</strong><span>S0–S10 path from brief to packaged site.</span></a>
        <a class="tile" href="/consent.html"><strong>Consent banner</strong><span>Compliance organism injected on tracking pages.</span></a>
      </div>
"""
    return shell(
        "Pages",
        "/components-pages.html",
        body,
        extra_head=components_extra_head(),
        subnav=components_subnav("/components-pages.html", catalog),
    )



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


def page_controls(wcag_doc: dict) -> str:
    criteria = wcag_doc.get("criteria") or []
    rows = []
    for row in criteria:
        if not isinstance(row, (list, tuple)) or len(row) < 3:
            continue
        cid, name, level, kit = row[0], row[1], row[2], row[3] if len(row) > 3 else ""
        level_u = str(level).upper()
        rows.append(
            f'<tr data-filter-row="{esc(cid)} {esc(name)} {esc(level_u)} {esc(kit)}" data-wcag-level="{esc(level_u)}">'
            f'<td class="mono">{esc(cid)}</td><td>{esc(name)}</td>'
            f'<td><span class="level-pill level-{esc(level_u)}">{esc(level_u)}</span></td>'
            f'<td class="hint">{esc(kit) if kit else "—"}</td></tr>'
        )
    about = wcag_doc.get("_about") or ""
    body = f"""
      <header>
        <p class="eyebrow">Kit settings</p>
        <h2>Controls</h2>
        <p class="lede">Customize how the kit measures and builds. Accessibility level is the first control: projects set <code>"wcag": "AA"</code> or <code>"AAA"</code> in <code>brief.json</code> (default AAA). <code>pass.py</code> and <code>comply.py</code> read that field. More studio controls (markets, budgets, lean mode) will land here next.</p>
      </header>

      <section class="section" id="wcag">
        <h3>WCAG 2.2 target</h3>
        <p class="hint">This toggle is a studio preview: it filters the criteria table and remembers your preference. A real project still needs the matching <code>wcag</code> value in its brief (S0) so craft checks enforce it.</p>
        <div class="control-bar" role="group" aria-label="WCAG level">
          <button type="button" class="control-btn" data-wcag-set="AA" aria-pressed="false">AA</button>
          <button type="button" class="control-btn" data-wcag-set="AAA" aria-pressed="true">AAA</button>
          <p class="control-status mono" data-wcag-status>Target: AAA (kit default)</p>
        </div>
        <div class="callout">
          <p><strong>AA</strong> — contrast minimum (1.4.3), resize, reflow, non-text contrast, text spacing, focus visible, multiple ways…</p>
          <p><strong>AAA</strong> — adds enhanced contrast (1.4.6), visual presentation, reading level duties, stricter keyboard and timing criteria, and every AA row. The kit’s default.</p>
          <p class="mono">brief.json → "wcag": "AAA"</p>
        </div>
      </section>

      <section class="section">
        <h3>Success criteria <span class="pill-count" data-wcag-count>{len(criteria)}</span></h3>
        <p class="hint">{esc(about)}</p>
        <div class="toolbar">
          <label class="mono" for="q">Filter</label>
          <input id="q" type="search" data-filter placeholder="1.4.6, contrast, axe…" autocomplete="off">
        </div>
        <p class="hint" data-filter-empty hidden>No criteria match.</p>
        <div class="table-wrap">
          <table class="spec" id="wcag-table">
            <thead><tr><th>Id</th><th>Name</th><th>Level</th><th>Kit evidence</th></tr></thead>
            <tbody>
              {''.join(rows)}
            </tbody>
          </table>
        </div>
      </section>
"""
    extra = '<script src="/js/controls.js" defer></script>'
    return shell("Controls", "/controls.html", body, extra_head=extra)


def page_tokens(tokens: dict) -> str:
    colors = tokens.get("color") or {}
    swatches = []
    for name, value in colors.items():
        swatches.append(
            f"""
          <div class="swatch-card" data-filter-row="{esc(name)} {esc(str(value))}">
            <div class="swatch-chip" style="background:{esc(str(value))}"></div>
            <div>
              <strong>{esc(name)}</strong>
              <div class="mono">{esc(str(value))}</div>
            </div>
          </div>"""
        )
    scale = tokens.get("type", {}).get("scale") or []
    scale_rows = "".join(
        f'<tr data-filter-row="scale {n}"><td class="mono">{n}px</td>'
        f'<td style="font-size:{n}px;line-height:1.2">The quick brown fox</td></tr>'
        for n in scale
    )
    space = tokens.get("space") or []
    space_cells = "".join(
        f'<div class="space-bar" data-filter-row="space {n}" style="width:{int(n)*2}px" title="{n}px"><span class="mono">{n}</span></div>'
        for n in space
    )
    faces = tokens.get("type", {}).get("faces") or []
    face_rows = "".join(
        f'<tr data-filter-row="{esc(f.get("family",""))}"><td>{esc(f.get("family",""))}</td>'
        f'<td>{esc(f.get("role",""))}</td><td class="mono">{esc(f.get("licence",""))}</td></tr>'
        for f in faces
        if isinstance(f, dict)
    )
    motion = tokens.get("motion") or {}
    states = tokens.get("states") or {}
    body = f"""
      <header>
        <p class="eyebrow">Sample project</p>
        <h2>Fixture tokens</h2>
        <p class="lede">Read from <code>engine/fixtures/sample/tokens.json</code> — the kind of system S7 completes and <code>designmd.py</code> exports. Explorer chrome stays separate; these swatches show project identity.</p>
      </header>
      <div class="toolbar">
        <label class="mono" for="q">Filter</label>
        <input id="q" type="search" data-filter placeholder="Colour name, size…" autocomplete="off">
      </div>
      <p class="hint" data-filter-empty hidden>No rows match.</p>
      <section class="section">
        <h3>Colour</h3>
        <div class="swatch-grid">{''.join(swatches)}</div>
      </section>
      <section class="section">
        <h3>Type scale</h3>
        <div class="table-wrap">
          <table class="spec">
            <thead><tr><th>Size</th><th>Sample</th></tr></thead>
            <tbody>{scale_rows}</tbody>
          </table>
        </div>
      </section>
      <section class="section">
        <h3>Faces</h3>
        <div class="table-wrap">
          <table class="spec">
            <thead><tr><th>Family</th><th>Role</th><th>Licence</th></tr></thead>
            <tbody>{face_rows}</tbody>
          </table>
        </div>
      </section>
      <section class="section">
        <h3>Space</h3>
        <div class="space-row">{space_cells}</div>
      </section>
      <section class="section">
        <h3>Motion &amp; states</h3>
        <p class="hint mono">easing: {esc(str(motion.get("easing","")))} · durations: {esc(", ".join(str(x) for x in (motion.get("durations") or [])))} · reduced: {esc(str(motion.get("reduced","")))}</p>
        <p class="hint">States: {esc(", ".join(states.keys()))}</p>
      </section>
"""
    return shell("Fixture tokens", "/tokens.html", body)


def page_consent(copy: dict) -> str:
    cats = copy.get("categories") or {}
    cat_html = []
    for key, meta in cats.items():
        if not isinstance(meta, dict):
            continue
        cat_html.append(
            f"""
          <div class="k-consent-cat">
            <input class="k-consent-box" type="checkbox" id="cat-{esc(key)}" data-cat="{esc(key)}">
            <label class="k-consent-label" for="cat-{esc(key)}">{esc(meta.get("label", key))}</label>
            <p class="k-consent-desc">{esc(meta.get("desc", ""))}</p>
          </div>"""
        )
    body = f"""
      <header>
        <p class="eyebrow">Primitive</p>
        <h2>Consent banner</h2>
        <p class="lede">Live demo of <code>primitives/consent.*</code>. Reject and accept stay equal. Open choices, save, or clear via the footer control. Built into tracking sites by <code>build.py</code>.</p>
      </header>
      <section class="section">
        <h3>Demo page</h3>
        <p class="hint">The banner docks at the bottom. Use <button type="button" class="k-consent-open" data-consent-open>Cookie settings</button> to reopen after a choice.</p>
        <p>Sample content stays usable while the region waits — not a modal trap.</p>
      </section>
      <div id="k-consent" class="k-consent" role="region" aria-labelledby="k-consent-title">
        <div class="k-consent-inner">
          <h2 class="k-consent-title" id="k-consent-title" tabindex="-1">{esc(copy.get("title", "Cookie choices"))}</h2>
          <p>{esc(copy.get("body", ""))}</p>
          <p><a href="#policy">{esc(copy.get("policy", "Cookie policy"))}</a></p>
          <fieldset class="k-consent-cats" data-consent-cats hidden>
            <legend class="k-consent-legend">{esc(copy.get("legend", "Choose"))}</legend>
            {''.join(cat_html)}
          </fieldset>
          <div class="k-consent-actions">
            <button type="button" class="k-consent-btn" data-consent-act="reject">{esc(copy.get("reject", "Reject all"))}</button>
            <button type="button" class="k-consent-btn" data-consent-act="accept">{esc(copy.get("accept", "Accept all"))}</button>
            <button type="button" class="k-consent-btn" data-consent-act="choose" aria-expanded="false">{esc(copy.get("choose", "Choose"))}</button>
            <button type="button" class="k-consent-btn" data-consent-act="save" hidden>{esc(copy.get("save", "Save choices"))}</button>
          </div>
        </div>
      </div>
"""
    extra = """
  <link rel="stylesheet" href="/css/consent.css">
  <script src="/js/consent.js" defer></script>
"""
    return shell("Consent banner", "/consent.html", body, extra_head=extra)


def page_jurisdictions(data: dict) -> str:
    """Browse markets, consent modes and laws from jurisdictions.json."""
    markets = data.get("jurisdictions") or {}
    mode_counts: dict[str, int] = {}
    rows = []
    for code in sorted(markets.keys()):
        meta = markets[code] or {}
        if not isinstance(meta, dict):
            continue
        name = str(meta.get("name") or code)
        parent = str(meta.get("parent") or "—")
        consent = str(meta.get("consent") or "—")
        mode_counts[consent] = mode_counts.get(consent, 0) + 1
        laws = meta.get("laws") or []
        if not isinstance(laws, list):
            laws = [str(laws)]
        law_items = "".join(f"<li>{esc(str(law))}</li>" for law in laws)
        laws_html = f'<ul class="law-list">{law_items}</ul>' if laws else "—"
        hay = " ".join(
            [
                code,
                name,
                parent,
                consent,
                " ".join(str(law) for law in laws),
            ]
        )
        rows.append(
            f"""
            <tr data-filter-row="{esc(hay)}">
              <td><code>{esc(code)}</code></td>
              <td>{esc(name)}</td>
              <td class="mono">{esc(parent)}</td>
              <td><span class="consent-mode" data-mode="{esc(consent)}">{esc(consent)}</span></td>
              <td>{laws_html}</td>
            </tr>"""
        )

    mode_order = ["opt-in", "opt-out", "notice"]
    mode_chips = []
    for mode in mode_order + sorted(k for k in mode_counts if k not in mode_order):
        if mode not in mode_counts:
            continue
        mode_chips.append(
            f'<button type="button" class="filter-chip" data-filter-chip="{esc(mode)}">'
            f'{esc(mode)} <span class="pill-count">{mode_counts[mode]}</span></button>'
        )

    about = data.get("_about", "")
    about_bit = (
        f'<p class="hint">{esc(str(about)[:220])}{"…" if len(str(about)) > 220 else ""}</p>'
        if about
        else ""
    )
    body = f"""
      <header>
        <p class="eyebrow">Compliance data</p>
        <h2>Jurisdictions</h2>
        <p class="lede">Markets, tracking consent modes and named laws from <code>engine/ref/compliance/jurisdictions.json</code>. Filter by code, market, parent, consent mode or statute. Read by <code>policy.py</code> and <code>comply.py</code> — design-level coverage, not legal advice.</p>
      </header>
      <p class="hint">Accessibility criteria (WCAG 2.2 AA / AAA) will live on the forthcoming <a href="/controls.html">Controls</a> page.</p>
      {about_bit}
      <div class="toolbar">
        <label class="mono" for="q">Filter</label>
        <input id="q" type="search" data-filter placeholder="Market, code, consent, law…" autocomplete="off">
      </div>
      <div class="chips" role="group" aria-label="Consent modes">
        <button type="button" class="filter-chip" data-filter-chip="">All <span class="pill-count">{len(rows)}</span></button>
        {''.join(mode_chips)}
      </div>
      <p class="hint" data-filter-empty hidden>No markets match.</p>
      <div class="table-wrap">
        <table class="spec">
          <thead>
            <tr>
              <th>Code</th>
              <th>Market</th>
              <th>Parent</th>
              <th>Consent</th>
              <th>Laws</th>
            </tr>
          </thead>
          <tbody>
            {''.join(rows) or '<tr><td colspan="5">No jurisdictions in the file.</td></tr>'}
          </tbody>
        </table>
      </div>
"""
    return shell("Jurisdictions", "/jurisdictions.html", body)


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
    if not COMPONENTS_CSS.is_file():
        die(f"missing {COMPONENTS_CSS}")
    if not COMPONENTS_CATALOG.is_file():
        die(f"missing {COMPONENTS_CATALOG}")
    for path in (FIX_TOKENS, FIX_BRIEF, FIX_SPECIMEN, WCAG22, JURISDICTIONS):
        if not path.is_file():
            die(f"missing {path}")
    CSS.mkdir(parents=True, exist_ok=True)
    JS.mkdir(parents=True, exist_ok=True)
    if not SRC_CSS.is_file():
        die(f"missing {SRC_CSS}")
    if not SRC_JS.is_file():
        die(f"missing {SRC_JS}")
    controls_js = JS / "controls.js"
    if not controls_js.is_file():
        die(f"missing {controls_js}")
    components_js = JS / "components.js"
    if not components_js.is_file():
        die(f"missing {components_js}")
    for path, label in (
        (TOKENS, "fixture tokens"),
        (CONSENT_JSON, "consent.json"),
        (CONSENT_CSS, "consent.css"),
        (CONSENT_JS, "consent.js"),
        (JURISDICTIONS, "jurisdictions.json"),
    ):
        if not path.is_file():
            die(f"missing {path} ({label})")
    # Copy layout + consent primitives into explorer css/js so hosted paths stay self-contained.
    (CSS / "primitives.css").write_text(PRIM.read_text(encoding="utf-8"), encoding="utf-8")
    (CSS / "components.css").write_text(COMPONENTS_CSS.read_text(encoding="utf-8"), encoding="utf-8")
    (CSS / "consent.css").write_text(CONSENT_CSS.read_text(encoding="utf-8"), encoding="utf-8")
    (JS / "consent.js").write_text(CONSENT_JS.read_text(encoding="utf-8"), encoding="utf-8")

    sections = parse_library(LIB.read_text(encoding="utf-8"))
    catalogue = json.loads(CAT.read_text(encoding="utf-8"))
    tokens = json.loads(FIX_TOKENS.read_text(encoding="utf-8"))
    brief = json.loads(FIX_BRIEF.read_text(encoding="utf-8"))
    specimen = json.loads(FIX_SPECIMEN.read_text(encoding="utf-8"))
    consent = json.loads(CONSENT_JSON.read_text(encoding="utf-8"))
    wcag_doc = json.loads(WCAG22.read_text(encoding="utf-8"))
    jurisdictions = json.loads(JURISDICTIONS.read_text(encoding="utf-8"))
    components_catalog = json.loads(COMPONENTS_CATALOG.read_text(encoding="utf-8"))

    pages = {
        "index.html": page_index(),
        "controls.html": page_controls(wcag_doc),
        "primitives.html": page_primitives(),
        "components.html": page_components(components_catalog),
        "components-atoms.html": page_components_atoms(components_catalog),
        "components-molecules.html": page_components_molecules(components_catalog),
        "components-organisms.html": page_components_organisms(components_catalog),
        "components-templates.html": page_components_templates(components_catalog),
        "components-pages.html": page_components_pages(components_catalog),
        "specimen.html": page_specimen(tokens, brief, specimen),
        "tokens.html": page_tokens(tokens),
        "consent.html": page_consent(consent),
        "jurisdictions.html": page_jurisdictions(jurisdictions),
        "library.html": page_library(sections),
        "catalogue.html": page_catalogue(catalogue),
        "pipeline.html": page_pipeline(),
        "tools.html": page_tools(),
    }
    for name, content in pages.items():
        (EXP / name).write_text(content, encoding="utf-8")
    market_n = len(jurisdictions.get("jurisdictions") or {})
    print(
        f"explorer: wrote {len(pages)} pages · {len(sections)} library sections · "
        f"{sum(1 for k, v in catalogue.items() if k != '_about' and isinstance(v, list))} catalogue lists · "
        f"{market_n} jurisdictions · {len(components_catalog.get('components') or [])} components · specimen plate from fixtures/sample"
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
