#!/usr/bin/env python3
"""Build and optionally serve the kit explorer: a static catalog of primitives,
controls, primitives, atomic components, and compliance.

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
    ("/jurisdictions.html", "Compliance"),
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
      <p class="meta">Kit catalog + controls. Set WCAG AA/AAA on Controls; projects store it as brief.json <code>wcag</code>.</p>
    </aside>
    <main class="main">
{body}
    </main>
  </div>
  <script src="/js/explorer.js" defer></script>
</body>
</html>
"""



def page_index() -> str:
    body = """
      <header>
        <p class="eyebrow">Living catalog</p>
        <h2>Never-ending design kit</h2>
        <p class="lede">Kit-native explorer for an automated front-end style guide: set AA/AAA controls, browse layout primitives and the full atomic stack through pages. No React or Storybook shell.</p>
      </header>
      <div class="tile-grid">
        <a class="tile" href="/controls.html"><strong>Controls</strong><span>WCAG 2.2 AA vs AAA (and more studio targets next). Projects store <code>brief.json</code> <code>wcag</code>.</span></a>
        <a class="tile" href="/primitives.html"><strong>Primitives</strong><span>Layout-only building blocks from <code>engine/primitives/</code>.</span></a>
        <a class="tile" href="/components.html"><strong>Components</strong><span>Atomic design: atoms → molecules → organisms (Carbon-depth catalog).</span></a>
        <a class="tile" href="/jurisdictions.html"><strong>Compliance</strong><span>Markets, consent modes and laws for <code>policy.py</code> / <code>comply.py</code>.</span></a>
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
    comps = [
        c
        for c in (catalog.get("components") or [])
        if c.get("layer") == layer and not c.get("alias_of")
    ]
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


LAYER_PAGE_HREF = {
    "atom": "/components-atoms.html",
    "molecule": "/components-molecules.html",
    "organism": "/components-organisms.html",
    "template": "/components-templates.html",
    "page": "/components-pages.html",
}


def page_components(catalog: dict) -> str:
    """Atomic design hub: layers, groups, and counts."""
    comps = catalog.get("components") or []
    primary = [c for c in comps if not c.get("alias_of")]
    layers = (catalog.get("ia") or {}).get("layers") or []
    counts: dict[str, int] = {}
    for c in primary:
        lid = c.get("layer") or ""
        counts[lid] = counts.get(lid, 0) + 1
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
            n = sum(1 for c in primary if c.get("group") == gid)
            href = LAYER_PAGE_HREF.get(layer_id, "/components.html")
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
        <p class="lede">Atomic design navigation: <strong>atoms → molecules → organisms → templates → pages</strong>. Layout lives under Primitives. UI is token-styled.</p>
        <p class="hint mono">Coverage: {len(catalog.get("carbon_core_targets") or [])} Carbon core targets · {len(primary)} entries ({len(comps) - len(primary)} aliases) · {len(groups)} groups.</p>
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
    return page_components_layer(
        catalog,
        "template",
        "Templates",
        "/components-templates.html",
        "Page-level layouts that place organisms into structure — content is still placeholder.",
    )


def page_components_pages(catalog: dict) -> str:
    return page_components_layer(
        catalog,
        "page",
        "Pages",
        "/components-pages.html",
        "Specific instances of templates with representative content — what users actually open.",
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
        <p class="eyebrow">Compliance</p>
        <h2>Markets &amp; jurisdictions</h2>
        <p class="lede">Markets, tracking consent modes and named laws from <code>engine/ref/compliance/jurisdictions.json</code>. Filter by code, market, parent, consent mode or statute. Read by <code>policy.py</code> and <code>comply.py</code> — design-level coverage, not legal advice.</p>
      </header>
      <p class="hint">Accessibility level is set on <a href="/controls.html">Controls</a> (<code>brief.json</code> <code>wcag</code>). Markets and consent modes here feed <code>policy.py</code> / <code>comply.py</code>.</p>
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




def build() -> None:
    if not PRIM.is_file():
        die(f"missing {PRIM}")
    if not COMPONENTS_CSS.is_file():
        die(f"missing {COMPONENTS_CSS}")
    if not COMPONENTS_CATALOG.is_file():
        die(f"missing {COMPONENTS_CATALOG}")
    for path in (WCAG22, JURISDICTIONS):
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
        "jurisdictions.html": page_jurisdictions(jurisdictions),
        # Consent demo kept for Components → chrome deep link (not on the rail).
        "consent.html": page_consent(consent),
    }
    for name, content in pages.items():
        (EXP / name).write_text(content, encoding="utf-8")
    market_n = len(jurisdictions.get("jurisdictions") or {})
    print(
        f"explorer: wrote {len(pages)} pages · {market_n} jurisdictions · "
        f"{len(components_catalog.get('components') or [])} components"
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
