#!/usr/bin/env python3
"""Build and optionally serve the kit explorer: Controls → Components → Compliance
(static catalog; layout primitives stay in engine/primitives/, not on the rail).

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
    ("/components.html", "Components"),
    ("/jurisdictions.html", "Compliance"),
]




def esc(s: str) -> str:
    return html.escape(s, quote=True)


def components_section(current: str) -> bool:
    return (
        current == "/components.html"
        or current.startswith("/components-")
        or current.startswith("/components/")
    )


def component_href(cid: str) -> str:
    return f"/components/{cid}.html"


def shell(title: str, current: str, body: str, extra_head: str = "", subnav: str = "") -> str:
    links = []
    for href, label in NAV:
        # Components parent is current when any components-* page is open
        if href == "/components.html" and components_section(current):
            # Leaf (Overview or layer) owns aria-current="page"; parent stays "true".
            cur = ' aria-current="true"'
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
  <a class="explorer-skip" href="#main">Skip to main content</a>
  <div class="shell">
    <div class="mobile-bar">
      <a class="brand" href="/">Never-ending design kit</a>
      <button type="button" class="nav-toggle" data-nav-toggle aria-expanded="false" aria-controls="explorer-rail">Menu</button>
    </div>
    <aside class="rail" id="explorer-rail">
      <a class="brand" href="/">Never-ending design kit</a>
      <p class="rail-label">Explorer</p>
      <nav aria-label="Explorer">
          {nav}
      </nav>
      <p class="meta">Set WCAG AA or AAA, pick markets, and export a contrast-safe project brief. Not a full accessibility audit.</p>
      <p class="meta rail-theme"><button type="button" class="linkish" data-clear-theme>Clear session theme</button></p>
    </aside>
    <div class="nav-backdrop" data-nav-backdrop hidden></div>
    <main class="main" id="main" tabindex="-1">
{body}
    </main>
  </div>
  <script src="/js/explorer.js" defer></script>
</body>
</html>
"""



def page_index(catalog: dict | None = None) -> str:
    catalog = catalog or {}
    primary = [c for c in (catalog.get("components") or []) if not c.get("alias_of")]
    counts: dict[str, int] = {}
    for c in primary:
        lid = c.get("layer") or ""
        counts[lid] = counts.get(lid, 0) + 1
    layers = (catalog.get("ia") or {}).get("layers") or []
    layer_cards = []
    for layer in layers:
        lid = layer.get("id") or ""
        n = counts.get(lid, 0)
        layer_cards.append(
            f'<a class="landing-card" href="{esc(layer.get("href") or "/components.html")}">'
            f'<span class="landing-card__count mono">{n}</span>'
            f'<strong>{esc(layer.get("label") or lid)}</strong>'
            f'<span>{esc(layer.get("summary") or "")}</span></a>'
        )
    body = f"""
      <section class="landing-hero" aria-labelledby="kit-brand">
        <div class="landing-hero__copy">
          <p class="landing-hero__kicker">Never-ending design kit</p>
          <h1 id="kit-brand">Build civic services people can finish.</h1>
          <p class="landing-hero__support">A complete interface kit for local government: tokens, components, service frames, and the checks that keep a site usable. Set AA or AAA, choose markets, and export a brief the build can enforce.</p>
          <div class="landing-hero__cta">
            <a class="cta-primary" href="/components.html">Browse components</a>
            <a class="cta-secondary" href="/controls.html">Open Controls</a>
            <a class="cta-secondary" href="/jurisdictions.html">View compliance</a>
          </div>
          <p class="landing-hero__meta mono">{len(primary)} components · atoms through pages<br>WCAG AA and AAA</p>
        </div>
        <div class="landing-stage k-comp-root" aria-label="Kit specimen">
          <div class="landing-stage__bar">
            <span>City of Example</span>
            <span class="k-badge k-badge--accent">In review</span>
          </div>
          <p class="landing-stage__title">Building permit</p>
          <p class="k-helper">PER-20418 · 18 Oak Street</p>
          <ol class="k-path" aria-label="Permit path">
            <li data-state="complete"><span>Submitted</span></li>
            <li data-state="current" aria-current="step"><span>In review</span></li>
            <li data-state="future"><span>Issued</span></li>
          </ol>
          <label class="k-label" for="land-search">Find a service</label>
          <input class="k-input" id="land-search" type="search" placeholder="Permit, bill, or record">
          <div class="k-btn-group">
            <a class="k-btn" href="/components-organisms.html#data-table">Open queue</a>
            <a class="k-btn k-btn--secondary" href="/components-molecules.html#lists">View lists</a>
          </div>
        </div>
      </section>
      <section class="landing-section" aria-labelledby="start-title">
        <p class="eyebrow">Start here</p>
        <h2 id="start-title" class="section-title">Three steps from brief to a public page</h2>
        <div class="landing-grid">
          <a class="landing-card" href="/controls.html"><span class="landing-card__count mono">01</span><strong>Controls</strong><span>Civic presets, AA and AAA contrast gates, and a downloadable project brief.</span></a>
          <a class="landing-card" href="/components.html"><span class="landing-card__count mono">02</span><strong>Components</strong><span>Atoms, molecules, organisms, templates, and pages for civic sites.</span></a>
          <a class="landing-card" href="/jurisdictions.html"><span class="landing-card__count mono">03</span><strong>Compliance</strong><span>Markets, consent modes, and the laws that decide required pages.</span></a>
        </div>
      </section>
      <section class="landing-section" aria-labelledby="foundations-title">
        <p class="eyebrow">Foundations</p>
        <h2 id="foundations-title" class="section-title">The decisions every screen shares</h2>
        <div class="landing-grid landing-grid--five">
          <a class="landing-card" href="/components-atoms.html#token-primary"><strong>Color</strong><span>Brand, text, surface, and status roles.</span></a>
          <a class="landing-card" href="/components-atoms.html#token-font-family"><strong>Type</strong><span>Families, sizes, and line height.</span></a>
          <a class="landing-card" href="/components-atoms.html#token-space"><strong>Space</strong><span>Spacing, grid, and container widths.</span></a>
          <a class="landing-card" href="/components-atoms.html#button"><strong>Targets</strong><span>Controls sized for touch and keyboard focus.</span></a>
          <a class="landing-card" href="/components-atoms.html#token-duration"><strong>Motion</strong><span>Durations and easing, with reduced motion respected.</span></a>
        </div>
      </section>
      <section class="landing-section" aria-labelledby="layers-title">
        <p class="eyebrow">Components</p>
        <h2 id="layers-title" class="section-title">From a single control to a finished service</h2>
        <div class="landing-grid">
          {"".join(layer_cards)}
        </div>
      </section>
      <section class="landing-section" aria-labelledby="collections-title">
        <p class="eyebrow">Collections</p>
        <h2 id="collections-title" class="section-title">Lists, tables, cards, and the rest of a working interface</h2>
        <div class="landing-grid">
          <a class="landing-card" href="/components-molecules.html#lists"><strong>Lists</strong><span>Description, action, directory, and collection lists.</span></a>
          <a class="landing-card" href="/components-organisms.html#tables"><strong>Tables</strong><span>Basic, striped, selectable, and tree tables.</span></a>
          <a class="landing-card" href="/components-organisms.html#cards"><strong>Cards</strong><span>Cards, card lists, card grids, and galleries.</span></a>
          <a class="landing-card" href="/components-molecules.html#form-patterns"><strong>Forms</strong><span>Fields, lookups, date and time, and file upload.</span></a>
          <a class="landing-card" href="/components-organisms.html#overlays"><strong>Overlays</strong><span>Dialogs, drawers, sheets, and menus.</span></a>
          <a class="landing-card" href="/components-organisms.html#chrome"><strong>Shell</strong><span>Headers, navigation, launchers, and footers.</span></a>
        </div>
      </section>
      <section class="landing-close" aria-labelledby="close-title">
        <h2 id="close-title">Ready for the public counter</h2>
        <p>Export the brief when contrast pairs pass and a market is selected. The catalog stays the place to check a pattern before it ships.</p>
        <a class="cta-primary" href="/controls.html">Start with Controls</a>
      </section>
"""
    return shell(
        "Overview",
        "/",
        body,
        extra_head='  <link rel="stylesheet" href="/css/components.css">\n',
    )


def controls_policy_payload(jurisdictions: dict) -> dict:
    """Compact rules + civic presets embedded in Controls for client-side policy preview."""
    js = jurisdictions.get("jurisdictions") or {}
    pages = jurisdictions.get("pages") or {}
    reqs = []
    for r in jurisdictions.get("requirements") or []:
        if not isinstance(r, dict) or r.get("kind") != "page":
            continue
        reqs.append(
            {
                "id": r.get("id"),
                "page": r.get("page"),
                "severity": r.get("severity", "fail"),
                "when": r.get("when") or {},
                "why": r.get("why") or "",
            }
        )
    return {
        "jurisdictions": {
            code: {"name": (meta or {}).get("name") or code, "parent": (meta or {}).get("parent")}
            for code, meta in js.items()
            if isinstance(meta, dict)
        },
        "pages": {
            k: {"title": (v or {}).get("title") or k}
            for k, v in pages.items()
            if isinstance(v, dict)
        },
        "requirements": reqs,
        "presets": [
            {
                "id": "us-local",
                "label": "US local government",
                "wcag": "AA",
                "sector": "public",
                "jurisdictions": ["US"],
                "forms_personal_data": True,
                "newsletter": False,
                "accounts": False,
                "ecommerce": False,
                "site_name": "City services",
                "deadline": "ADA Title II (DOJ): many state/local government websites need WCAG 2.1 AA by 2026–2027. This kit targets WCAG 2.2 AA so you stay ahead of 2028 readiness.",
            },
            {
                "id": "us-ca",
                "label": "California city / county",
                "wcag": "AA",
                "sector": "public",
                "jurisdictions": ["US-CA"],
                "forms_personal_data": True,
                "newsletter": False,
                "accounts": False,
                "ecommerce": False,
                "site_name": "County services",
                "deadline": "California public sites inherit ADA Title II timelines plus Unruh and CCPA/CPRA privacy duties when personal data is collected.",
            },
            {
                "id": "eu-public",
                "label": "EU public body",
                "wcag": "AA",
                "sector": "public",
                "jurisdictions": ["EU"],
                "forms_personal_data": True,
                "newsletter": False,
                "accounts": False,
                "ecommerce": False,
                "site_name": "Public services",
                "deadline": "EU Web Accessibility Directive already applies to public-sector sites; the European Accessibility Act brought wider obligations from June 2025.",
            },
            {
                "id": "uk-public",
                "label": "UK public sector",
                "wcag": "AA",
                "sector": "public",
                "jurisdictions": ["UK"],
                "forms_personal_data": True,
                "newsletter": False,
                "accounts": False,
                "ecommerce": False,
                "site_name": "Council services",
                "deadline": "UK Public Sector Bodies Accessibility Regulations require an accessibility statement and WCAG conformance for public-sector websites.",
            },
        ],
        "priority_markets": ["US", "US-CA", "US-states", "EU", "DE", "UK", "CA", "CA-ON", "AU", "NZ"],
    }


def components_extra_head() -> str:
    return (
        '  <link rel="stylesheet" href="/css/components.css">\n'
        '  <script src="/js/components.js" defer></script>\n'
        '  <script src="/js/components-live.js" defer></script>\n'
    )


def components_subnav(current: str, catalog: dict) -> str:
    """Side navigation: Components overview, then every component under its layer and group."""
    layers = (catalog.get("ia") or {}).get("layers") or []
    groups_meta = catalog.get("groups") or {}
    layer_groups = catalog.get("layer_groups") or {}
    primary = [c for c in (catalog.get("components") or []) if not c.get("alias_of")]
    current_id = ""
    if current.startswith("/components/") and current.endswith(".html"):
        current_id = current[len("/components/") : -len(".html")]
    bits = [
        '<nav class="subnav" aria-label="Components">',
        '<label class="subnav-filter" for="component-nav-q">Find a component</label>',
        '<input id="component-nav-q" type="search" data-component-nav-filter placeholder="button, table, card…" autocomplete="off">',
    ]
    overview_cur = ' aria-current="page"' if current == "/components.html" else ""
    bits.append(f'<a class="subnav__link" href="/components.html"{overview_cur}>Overview</a>')
    for layer in layers:
        lid = layer.get("id") or ""
        layer_href = layer.get("href") or "/components.html"
        layer_label = layer.get("label") or lid
        layer_open = current == layer_href or any(
            c.get("id") == current_id and c.get("layer") == lid for c in primary
        )
        bits.append(f'<details class="subnav-layer"{" open" if layer_open else ""}>')
        bits.append(f"<summary>{esc(layer_label)}</summary>")
        layer_cur = ' aria-current="page"' if current == layer_href else ""
        bits.append(
            f'<a class="subnav__link" href="{esc(layer_href)}"{layer_cur}>All {esc(layer_label.lower())}</a>'
        )
        for gid in layer_groups.get(lid) or []:
            items = [
                c
                for c in primary
                if c.get("layer") == lid and c.get("group") == gid
            ]
            items.sort(key=lambda c: (c.get("order") or 999, c.get("name") or ""))
            if not items:
                continue
            meta = groups_meta.get(gid) or {}
            group_open = any(c.get("id") == current_id for c in items)
            bits.append(f'<details class="subnav-group"{" open" if group_open else ""}>')
            bits.append(f'<summary>{esc(meta.get("label") or gid)}</summary>')
            for c in items:
                cid = c.get("id") or ""
                href = component_href(cid)
                cur = ' aria-current="page"' if cid == current_id else ""
                bits.append(
                    f'<a class="subnav__link subnav__component" href="{esc(href)}"{cur} data-component-nav="{esc(cid)}">{esc(c.get("name") or cid)}</a>'
                )
            bits.append("</details>")
        bits.append("</details>")
    bits.append("</nav>")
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


def prepare_demo(demo_html: str) -> str:
    """Placeholder specimen links stay on the page instead of jumping to the top."""
    return re.sub(
        r"""href=(["'])#\1""",
        r'href=\1#\1 data-specimen-link',
        demo_html,
    )


def component_card(c: dict) -> str:
    cid = c.get("id") or ""
    name = c.get("name") or cid
    layer = c.get("layer") or ""
    status = c.get("status") or "draft"
    summary = c.get("summary") or ""
    tags = ", ".join(c.get("tags") or [])
    states = ", ".join(c.get("states") or [])
    group = c.get("group") or ""
    group_label = c.get("group_label") or group
    files = c.get("files") or {}
    demo_rel = files.get("demo") or ""
    demo_html = ""
    if demo_rel:
        demo_path = COMPONENTS / demo_rel
        if demo_path.is_file():
            demo_html = prepare_demo(demo_path.read_text(encoding="utf-8"))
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
            f'    <h4><a href="{esc(component_href(cid))}">{esc(name)}</a> <span class="pill-count mono">{esc(cid)}</span></h4>',
            f'    <p class="hint">{esc(summary)}{more}</p>',
            f'    <p class="hint mono">states: {esc(states) or "—"} · tags: {esc(tags) or "—"}</p>',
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
    parts = []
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
            f'<a class="tile" href="{esc(layer.get("href") or "/components.html")}"><strong>{esc(layer.get("label") or lid)}{n_html}</strong>'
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
                f'<tr data-filter-row="{esc(((g.get("label") or gid) + " " + layer_id + " " + (g.get("summary") or "")).lower())}">'
                f'<td><a href="{esc(href)}#{esc(gid)}">{esc(g.get("label") or gid)}</a></td>'
                f'<td class="mono">{esc(layer_id)}</td>'
                f'<td class="mono">{n}</td>'
                f'<td class="hint">{esc(g.get("summary") or "")}</td></tr>'
            )
    by_id = {c.get("id"): c for c in comps}
    component_rows = []
    for c in sorted(comps, key=lambda item: ((item.get("name") or item.get("id") or "").lower(), item.get("id") or "")):
        cid = c.get("id") or ""
        name = c.get("name") or cid
        layer = c.get("layer") or ""
        alias = c.get("alias_of") or ""
        target = by_id.get(alias) if alias else c
        target_layer = (target or c).get("layer") or layer
        target_id = alias or cid
        href = component_href(target_id) if target_id else LAYER_PAGE_HREF.get(target_layer, "/components.html")
        label = f'{name} <span class="hint">alias of {esc(alias)}</span>' if alias else esc(name)
        hay = f"{cid} {name} {layer} {c.get('group_label') or ''} {c.get('summary') or ''} {alias}".lower()
        component_rows.append(
            f'<tr data-filter-row="{esc(hay)}">'
            f'<td><a href="{esc(href)}">{label}</a></td>'
            f'<td class="mono">{esc(layer)}</td>'
            f'<td class="hint">{esc(c.get("group_label") or "—")}</td>'
            f'<td class="hint">{esc(c.get("summary") or "")}</td></tr>'
        )
    body = f"""
      {components_breadcrumb([("/", "Explorer"), ("", "Components")])}
      <header>
        <p class="eyebrow">Information architecture</p>
        <h1>Components</h1>
        <p class="lede">Atomic design for civic sites: <strong>atoms → molecules → organisms → templates → pages</strong>. Templates and pages are city service frames. Layout primitives stay in the kit engine (not on this rail). UI follows your Controls tokens when a session theme is applied.</p>
        <p class="hint mono">Catalog coverage: {len(catalog.get("coverage_targets") or [])} kit targets · {len(primary)} entries ({len(comps) - len(primary)} aliases) · {len(groups)} groups.</p>
      </header>
      <div class="tile-grid ia-layers">
        {"".join(cards)}
      </div>
      <section class="section">
        <h2 class="section-title">Groups and components</h2>
        <p class="hint">Search a group or a component name, including lists, tables, and cards. Groups nest under each atomic layer.</p>
        <div class="toolbar">
          <label class="mono" for="ia-q">Filter catalog</label>
          <input id="ia-q" type="search" data-filter placeholder="list, table, card…" autocomplete="off">
        </div>
        <p class="hint" data-filter-empty hidden role="status">No groups or components match.</p>
        <div class="table-wrap">
          <table class="spec">
            <caption class="k-vh">Component groups</caption>
            <thead><tr><th>Group</th><th>Layer</th><th>Count</th><th>Role</th></tr></thead>
            <tbody>
              {"".join(group_rows)}
            </tbody>
          </table>
        </div>
        <div class="table-wrap">
          <table class="spec">
            <caption class="k-vh">All components</caption>
            <thead><tr><th>Component</th><th>Layer</th><th>Group</th><th>Summary</th></tr></thead>
            <tbody>
              {"".join(component_rows)}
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
        <h1>{esc(title)}</h1>
        <p class="lede">{lede}</p>
        <p class="hint mono"><span data-comp-count>{len(comps)}</span> components on this layer</p>
      </header>
      <div class="toolbar">
        <label class="mono" for="comp-q">Filter</label>
        <input id="comp-q" type="search" data-comp-filter placeholder="button, tabs, modal…" autocomplete="off">
      </div>
      <p class="hint" data-comp-empty hidden role="status">No components match.</p>
      {render_grouped_components(catalog, layer)}
"""
    return shell(
        title,
        path,
        body,
        extra_head=components_extra_head(),
        subnav=components_subnav(path, catalog),
    )


def page_component(catalog: dict, component: dict) -> str:
    cid = component.get("id") or ""
    name = component.get("name") or cid
    layer = component.get("layer") or ""
    layer_href = LAYER_PAGE_HREF.get(layer, "/components.html")
    layer_label = next(
        (
            item.get("label") or layer
            for item in ((catalog.get("ia") or {}).get("layers") or [])
            if item.get("id") == layer
        ),
        layer,
    )
    body = f"""
      {components_breadcrumb([("/", "Explorer"), ("/components.html", "Components"), (layer_href, layer_label), ("", name)])}
      <header>
        <p class="eyebrow">{esc(layer)} · {esc(component.get("group_label") or component.get("group") or "")}</p>
        <h1>{esc(name)}</h1>
        <p class="lede">{esc(component.get("summary") or "")}</p>
      </header>
      {component_card(component)}
"""
    return shell(
        name,
        component_href(cid),
        body,
        extra_head=components_extra_head(),
        subnav=components_subnav(component_href(cid), catalog),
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


def page_controls(wcag_doc: dict, jurisdictions: dict) -> str:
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
    payload = controls_policy_payload(jurisdictions)
    policy_json = html.escape(json.dumps(payload, ensure_ascii=False), quote=False)
    # Use a JSON script so controls.js can parse without eval.
    policy_script = (
        '<script type="application/json" id="kit-policy-data">'
        + json.dumps(payload, ensure_ascii=False)
        + "</script>"
    )
    del policy_json  # payload is embedded via policy_script only
    presets_html = []
    for p in payload["presets"]:
        presets_html.append(
            f'<button type="button" class="control-btn preset-btn" data-preset="{esc(p["id"])}">'
            f'{esc(p["label"])}</button>'
        )
    priority = set(payload.get("priority_markets") or [])
    js_meta = payload.get("jurisdictions") or {}
    market_priority = []
    market_more = []
    for code in payload.get("priority_markets") or []:
        if code not in js_meta:
            continue
        market_priority.append(
            f'<label class="studio-check market-chip" for="market-{esc(code)}">'
            f'<input id="market-{esc(code)}" type="checkbox" data-market="{esc(code)}">'
            f'<span class="studio-field-label"><code class="mono">{esc(code)}</code> {esc(js_meta[code]["name"])}</span>'
            f"</label>"
        )
    for code, meta in sorted(js_meta.items(), key=lambda kv: kv[0]):
        if code in priority:
            continue
        market_more.append(
            f'<label class="studio-check market-chip" for="market-{esc(code)}">'
            f'<input id="market-{esc(code)}" type="checkbox" data-market="{esc(code)}">'
            f'<span class="studio-field-label"><code class="mono">{esc(code)}</code> {esc(meta["name"])}</span>'
            f"</label>"
        )
    color_fields = [
        ("paper", "Paper", "#ffffff", "Page background"),
        ("ink", "Ink", "#16191d", "Body text"),
        ("ink-2", "Ink muted", "#454b52", "Secondary text"),
        ("tint", "Tint", "#eef1ee", "Panels / surfaces"),
        ("accent", "Accent", "#1f4d3a", "Primary actions / links"),
        ("focus", "Focus", "#16191d", "Focus ring"),
    ]
    color_inputs = []
    for key, label, default, hint in color_fields:
        color_inputs.append(
            f'<label class="studio-field" for="color-{esc(key)}">'
            f'<span class="studio-field-label">{esc(label)}</span>'
            f'<span class="studio-field-hint">{esc(hint)}</span>'
            f'<span class="studio-color">'
            f'<input id="color-{esc(key)}" type="color" data-color="{esc(key)}" value="{esc(default)}" aria-label="{esc(label)} color">'
            f'<input type="text" class="mono studio-hex" data-color-hex="{esc(key)}" value="{esc(default)}" maxlength="7" spellcheck="false" aria-label="{esc(label)} hex">'
            f"</span></label>"
        )
    body = f"""
      <header>
        <p class="eyebrow">Civic kit studio</p>
        <h1>Controls</h1>
        <p class="lede">Built for local government and civic agencies racing toward public-sector accessibility deadlines through 2028. Pick a civic preset, set WCAG AA or AAA, tune contrast-safe colors, then download a project brief your build tools can enforce.</p>
      </header>

      <section class="section studio-status-wrap" id="studio-status">
        <div class="studio-banner" data-studio-banner data-state="warn">
          <p class="studio-banner-title" data-studio-banner-title role="status" aria-live="polite">Contrast gates · AA</p>
          <p class="hint" data-studio-banner-detail>Not a full WCAG audit. Contrast pairs and markets unlock export; craft checks still run in the studio build.</p>
          <p class="studio-banner-jump"><a href="#export">Jump to apply &amp; export</a></p>
        </div>
      </section>

      <section class="section" id="civic">
        <h2 class="section-title">Civic starting point</h2>
        <p class="hint">Presets set sector, markets, and a WCAG floor common to public bodies. Not legal advice—confirm timelines with counsel.</p>
        <div class="control-bar studio-actions" role="group" aria-label="Civic presets">
          {''.join(presets_html)}
        </div>
        <p class="callout mandate-note" data-mandate-note>Choose a preset to see mandate context for your markets.</p>
        <div class="studio-grid studio-grid--prefs">
          <fieldset class="studio-fieldset">
            <legend class="studio-field-label">Sector</legend>
            <div class="control-bar" role="group" aria-label="Sector">
              <button type="button" class="control-btn" data-sector-set="public" aria-pressed="true">Public</button>
              <button type="button" class="control-btn" data-sector-set="nonprofit" aria-pressed="false">Nonprofit</button>
              <button type="button" class="control-btn" data-sector-set="commercial" aria-pressed="false">Commercial</button>
            </div>
          </fieldset>
          <label class="studio-field studio-check" for="flag-forms">
            <input id="flag-forms" type="checkbox" data-flag="forms_personal_data" checked>
            <span class="studio-field-label">Contact / personal-data forms</span>
          </label>
          <label class="studio-field studio-check" for="flag-newsletter">
            <input id="flag-newsletter" type="checkbox" data-flag="newsletter">
            <span class="studio-field-label">Newsletter signup</span>
          </label>
          <label class="studio-field studio-check" for="flag-accounts">
            <input id="flag-accounts" type="checkbox" data-flag="accounts">
            <span class="studio-field-label">User accounts</span>
          </label>
          <label class="studio-field studio-check" for="flag-ecommerce">
            <input id="flag-ecommerce" type="checkbox" data-flag="ecommerce">
            <span class="studio-field-label">E-commerce / payments</span>
          </label>
          <label class="studio-field studio-check" for="flag-tracking">
            <input id="flag-tracking" type="checkbox" data-flag="tracking">
            <span class="studio-field-label">Analytics / non-essential cookies</span>
          </label>
          <label class="studio-field studio-check" for="flag-marketing">
            <input id="flag-marketing" type="checkbox" data-flag="sells_or_shares">
            <span class="studio-field-label">Sale, sharing, or targeted ads</span>
          </label>
          <label class="studio-field studio-check" for="flag-children">
            <input id="flag-children" type="checkbox" data-flag="children">
            <span class="studio-field-label">Services directed to children</span>
          </label>
        </div>
        <fieldset class="studio-fieldset markets-fieldset">
          <legend class="studio-subhead">Markets</legend>
          <p class="hint">Selected markets expand to parent regions when the brief is enforced (for example California also brings United States).</p>
          <div class="market-grid" data-market-priority>
            {''.join(market_priority)}
          </div>
          <details class="studio-details">
            <summary>More markets</summary>
            <div class="market-grid" data-market-more>
              {''.join(market_more)}
            </div>
          </details>
        </fieldset>
        <h3 class="studio-subhead">Required pages for this brief</h3>
        <p class="hint">Live preview of pages your markets will require. Fail items block packaging; warn items are recommended.</p>
        <div class="table-wrap">
          <table class="spec" id="policy-pages">
            <thead><tr><th>Page</th><th>Need</th><th>Why</th></tr></thead>
            <tbody data-policy-pages></tbody>
          </table>
        </div>
        <p class="hint mono" data-policy-status role="status">Select markets to preview required pages.</p>
      </section>

      <section class="section" id="wcag">
        <h2 class="section-title">WCAG 2.2 target</h2>
        <p class="hint">Sets contrast thresholds here and filters the criteria table. The same value is stored on the project brief so build checks enforce it. Civic default is AA; raise to AAA when you can.</p>
        <div class="control-bar" role="group" aria-label="WCAG level">
          <button type="button" class="control-btn" data-wcag-set="AA" aria-pressed="true">AA</button>
          <button type="button" class="control-btn" data-wcag-set="AAA" aria-pressed="false">AAA</button>
          <p class="control-status mono" data-wcag-status>Target: AA (civic default)</p>
        </div>
        <div class="callout">
          <p><strong>AA</strong> — contrast minimum 4.5:1 for text (1.4.3), 3:1 non-text (1.4.11). Typical public-sector floor.</p>
          <p><strong>AAA</strong> — enhanced contrast 7:1 for text (1.4.6), plus every AA duty. Opt in when your agency can meet the higher bar.</p>
        </div>
      </section>

      <section class="section" id="appearance">
        <h2 class="section-title">Appearance</h2>
        <p class="hint">These colors become your project tokens. Failing contrast pairs block export until fixed or auto-corrected.</p>
        <div class="studio-grid">
          {''.join(color_inputs)}
        </div>
        <div class="control-bar studio-actions">
          <button type="button" class="control-btn" data-studio-fix>Fix colors for target</button>
          <button type="button" class="control-btn" data-studio-reset>Reset defaults</button>
        </div>
        <div class="table-wrap">
          <table class="spec" id="contrast-table">
            <thead><tr><th>Pair</th><th>Role</th><th>Ratio</th><th>Need</th><th>Status</th></tr></thead>
            <tbody data-contrast-body></tbody>
          </table>
        </div>
      </section>

      <section class="section" id="studio-prefs">
        <h2 class="section-title">Studio preferences</h2>
        <p class="hint">Written into the exported brief for craft checks in the studio build.</p>
        <div class="studio-grid studio-grid--prefs">
          <label class="studio-field" for="site-name">
            <span class="studio-field-label">Site name</span>
            <input id="site-name" type="text" data-pref="site_name" value="City services" autocomplete="organization">
          </label>
          <label class="studio-field studio-check" for="lean-mode">
            <input id="lean-mode" type="checkbox" data-pref="lean_mode" checked>
            <span class="studio-field-label">Lean mode</span>
            <span class="studio-field-hint">Prefer smaller payloads and simpler chrome</span>
          </label>
          <label class="studio-field" for="reading-level">
            <span class="studio-field-label">Reading level</span>
            <span class="studio-field-hint">Target grade (AAA visual presentation duties)</span>
            <input id="reading-level" type="number" min="1" max="16" step="1" data-pref="reading_level" value="8">
          </label>
          <label class="studio-field" for="page-weight">
            <span class="studio-field-label">Page weight (MB)</span>
            <span class="studio-field-hint">Budget ceiling for builds</span>
            <input id="page-weight" type="number" min="0.2" max="5" step="0.1" data-pref="page_weight_mb" value="1.5">
          </label>
        </div>
      </section>

      <section class="section" id="preview">
        <h2 class="section-title">Live preview</h2>
        <p class="hint">Component chrome with your tokens. Apply session theme only after contrast gates pass.</p>
        <div class="studio-preview k-comp-root" data-studio-preview>
          <p class="studio-preview-lede">Body text on paper with muted support copy for secondary roles.</p>
          <p class="studio-preview-mute">Muted ink for captions and helper text.</p>
          <div class="studio-preview-actions">
            <button type="button" class="k-btn">Primary</button>
            <button type="button" class="k-btn k-btn--secondary">Secondary</button>
            <a class="studio-preview-link" href="#preview">Text link</a>
          </div>
          <div class="studio-preview-panel">Panel tint surface with ink.</div>
          <p class="studio-preview-focus"><button type="button" class="k-btn k-btn--ghost">Focus me</button></p>
        </div>
      </section>

      <section class="section export-panel" id="export">
        <h2 class="section-title">Apply &amp; export</h2>
        <p class="hint">Downloads are project-ready files. Session apply carries tokens into Components only when contrast gates pass.</p>
        <div class="control-bar studio-actions" role="group" aria-label="Apply and export" aria-describedby="export-status">
          <button type="button" class="control-btn" data-studio-apply>Apply to explorer</button>
          <button type="button" class="control-btn" data-export="brief" disabled>Download brief.json</button>
          <button type="button" class="control-btn" data-export="tokens" disabled>Download tokens.json</button>
          <button type="button" class="control-btn" data-export="css" disabled>Download tokens.css</button>
          <button type="button" class="control-btn" data-export="checklist" disabled>Download pages checklist</button>
        </div>
        <p class="hint mono" id="export-status" data-export-status role="status">Export locked until contrast pairs pass the selected WCAG level and at least one market is selected.</p>
        <details class="studio-details">
          <summary>Export preview</summary>
          <pre class="mono studio-code" data-export-preview></pre>
        </details>
      </section>

      <details class="section studio-details criteria-details">
        <summary>Success criteria <span class="pill-count" data-wcag-count>{len(criteria)}</span></summary>
        <p class="hint">{esc(about)}</p>
        <div class="toolbar">
          <label class="mono" for="q">Filter</label>
          <input id="q" type="search" data-filter placeholder="1.4.6, contrast, axe…" autocomplete="off">
        </div>
        <p class="hint" data-filter-empty hidden role="status">No criteria match.</p>
        <div class="table-wrap">
          <table class="spec" id="wcag-table">
            <thead><tr><th>Id</th><th>Name</th><th>Level</th><th>Kit evidence</th></tr></thead>
            <tbody>
              {''.join(rows)}
            </tbody>
          </table>
        </div>
      </details>
"""
    extra = (
        '  <link rel="stylesheet" href="/css/components.css">\n'
        f"  {policy_script}\n"
        '  <script src="/js/controls.js" defer></script>\n'
    )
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
        <h1>Consent banner</h1>
        <p class="lede">Live consent banner demo. Reject and accept stay equal. Open choices, save, or clear via the footer control. Sites with tracking bake this into the build.</p>
      </header>
      <section class="section">
        <h2 class="section-title">Demo page</h2>
        <p class="hint">The banner docks at the bottom. Use <button type="button" class="k-consent-open" data-consent-open>Cookie settings</button> to reopen after a choice.</p>
        <p>Sample content stays usable while the region waits — not a modal trap.</p>
      </section>
      <section class="section" id="policy">
        <h2 class="section-title">Cookie policy (demo stub)</h2>
        <p class="hint">Placeholder page for the banner’s policy link. Real projects ship a market-required cookie / privacy choices page from the exported brief.</p>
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

    about = str(data.get("_about") or "").strip()
    about_civic = (
        "Each market names a consent mode and the laws that drive required pages "
        "(privacy, cookies, accessibility statement, and more). Use Controls to pick "
        "markets for a brief; this page is the full catalog."
    )
    about_bit = f'<p class="hint">{esc(about_civic)}</p>'
    if about:
        about_bit += (
            f'<details class="studio-details"><summary>Data file notes</summary>'
            f'<p class="hint">{esc(about)}</p></details>'
        )
    body = f"""
      <header>
        <p class="eyebrow">Compliance</p>
        <h1>Compliance</h1>
        <p class="lede">Markets, tracking consent modes, and named laws. Filter by code, market, parent, consent mode, or statute. Design-level coverage for civic briefs — not legal advice.</p>
        <p class="hint">Set WCAG AA or AAA on <a href="/controls.html">Controls</a>. Markets and consent modes here feed the required-pages preview and packaging checks.</p>
        {about_bit}
      </header>
      <div class="toolbar">
        <label class="mono" for="q">Filter</label>
        <input id="q" type="search" data-filter placeholder="Market, code, consent, law…" autocomplete="off">
      </div>
      <div class="chips" role="group" aria-label="Consent modes">
        <button type="button" class="filter-chip" data-filter-chip="">All <span class="pill-count">{len(rows)}</span></button>
        {''.join(mode_chips)}
      </div>
      <p class="hint" data-filter-empty hidden role="status">No markets match.</p>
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
    return shell("Compliance", "/jurisdictions.html", body)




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
        "index.html": page_index(components_catalog),
        "controls.html": page_controls(wcag_doc, jurisdictions),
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
    component_dir = EXP / "components"
    component_dir.mkdir(parents=True, exist_ok=True)
    keep = set()
    for component in components_catalog.get("components") or []:
        if component.get("alias_of"):
            continue
        cid = component.get("id") or ""
        if not cid:
            continue
        keep.add(f"{cid}.html")
        (component_dir / f"{cid}.html").write_text(
            page_component(components_catalog, component), encoding="utf-8"
        )
    for stale in component_dir.glob("*.html"):
        if stale.name not in keep:
            stale.unlink()
    market_n = len(jurisdictions.get("jurisdictions") or {})
    print(
        f"explorer: wrote {len(pages)} pages and {len(keep)} component pages · {market_n} jurisdictions · "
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
