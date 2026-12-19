(() => {
  const STUDIO_KEY = "kit-explorer-studio";
  const WCAG_KEY = "kit-explorer-wcag";
  const order = { A: 1, AA: 2, AAA: 3 };

  const DEFAULTS = {
    wcag: "AA",
    color: {
      paper: "#ffffff",
      ink: "#16191d",
      "ink-2": "#454b52",
      tint: "#eef1ee",
      accent: "#1f4d3a",
      focus: "#16191d",
    },
    site_name: "City services",
    lang: "en",
    site_url: "https://example.gov",
    security_contact: "mailto:security@example.gov",
    lean_mode: true,
    reading_level: 8,
    page_weight_mb: 1.5,
    sector: "public",
    jurisdictions: ["US"],
    forms_personal_data: true,
    newsletter: false,
    accounts: false,
    ecommerce: false,
    children: false,
    tracking: false,
    sells_or_shares: false,
    preset: "us-local",
    themeApplied: false,
  };

  function readPolicyData() {
    const el = document.getElementById("kit-policy-data");
    if (!el) return { jurisdictions: {}, pages: {}, requirements: [], presets: [] };
    try {
      return JSON.parse(el.textContent || "{}");
    } catch (_) {
      return { jurisdictions: {}, pages: {}, requirements: [], presets: [] };
    }
  }

  const POLICY = readPolicyData();

  const COLOR_LABELS = {
    paper: "Paper",
    ink: "Ink",
    "ink-2": "Ink muted",
    tint: "Tint",
    accent: "Accent",
    focus: "Focus",
  };

  const PAIRS = [
    { id: "ink-paper", fg: "ink", bg: "paper", role: "Body text", kind: "text" },
    { id: "ink2-paper", fg: "ink-2", bg: "paper", role: "Secondary text", kind: "text" },
    { id: "accent-paper", fg: "accent", bg: "paper", role: "Links / secondary", kind: "text" },
    { id: "paper-accent", fg: "paper", bg: "accent", role: "Primary button", kind: "text" },
    { id: "ink-tint", fg: "ink", bg: "tint", role: "Text on panel", kind: "text" },
    { id: "focus-paper", fg: "focus", bg: "paper", role: "Focus ring (1.4.11)", kind: "ui" },
  ];

  const buttons = Array.from(document.querySelectorAll("[data-wcag-set]"));
  const status = document.querySelector("[data-wcag-status]");
  const countEl = document.querySelector("[data-wcag-count]");
  const rows = Array.from(document.querySelectorAll("#wcag-table [data-wcag-level]"));
  const input = document.querySelector("[data-filter]");
  const empty = document.querySelector("[data-filter-empty]");
  const contrastBody = document.querySelector("[data-contrast-body]");
  const banner = document.querySelector("[data-studio-banner]");
  const bannerTitle = document.querySelector("[data-studio-banner-title]");
  const bannerDetail = document.querySelector("[data-studio-banner-detail]");
  const bannerJump = document.querySelector("[data-studio-banner-jump]");
  const briefMemory = document.querySelector("[data-brief-memory]");
  const preview = document.querySelector("[data-studio-preview]");
  const exportStatus = document.querySelector("[data-export-status]");
  const exportNote = document.querySelector("[data-export-note]");
  const applyStatus = document.querySelector("[data-apply-status]");
  const exportPreview = document.querySelector("[data-export-preview]");
  const exportBtns = Array.from(document.querySelectorAll("[data-export]"));
  const policyPagesBody = document.querySelector("[data-policy-pages]");
  const policyStatus = document.querySelector("[data-policy-status]");
  const policyLive = document.querySelector("[data-policy-live]");
  const marketCount = document.querySelector("[data-market-count]");
  const moreMarkets = document.querySelector("[data-more-markets]");
  const mandateNote = document.querySelector("[data-mandate-note]");
  const wcagGate = document.querySelector("[data-wcag-gate]");
  const appearanceStatus = document.querySelector("[data-appearance-status]");

  let hadStoredBrief = false;
  let resetArmed = false;
  let state = loadState();

  function clone(obj) {
    return JSON.parse(JSON.stringify(obj));
  }

  function normHex(v) {
    let h = String(v || "").trim().toLowerCase();
    if (!h.startsWith("#")) h = "#" + h;
    if (/^#[0-9a-f]{3}$/.test(h)) {
      h = "#" + h[1] + h[1] + h[2] + h[2] + h[3] + h[3];
    }
    return /^#[0-9a-f]{6}$/.test(h) ? h : null;
  }

  function loadState() {
    let stored = null;
    try {
      stored = JSON.parse(localStorage.getItem(STUDIO_KEY) || "null");
    } catch (_) {
      stored = null;
    }
    const next = clone(DEFAULTS);
    hadStoredBrief = !!(stored && typeof stored === "object");
    if (stored && typeof stored === "object") {
      if (stored.wcag === "AA" || stored.wcag === "AAA") next.wcag = stored.wcag;
      if (stored.color && typeof stored.color === "object") {
        for (const k of Object.keys(next.color)) {
          const hx = normHex(stored.color[k]);
          if (hx) next.color[k] = hx;
        }
      }
      if (typeof stored.site_name === "string" && stored.site_name.trim()) {
        next.site_name = stored.site_name.trim().slice(0, 80);
      }
      if (stored.lang === "en" || stored.lang === "es") next.lang = stored.lang;
      if (typeof stored.site_url === "string" && stored.site_url.trim()) {
        next.site_url = stored.site_url.trim().slice(0, 200);
      }
      if (typeof stored.security_contact === "string" && stored.security_contact.trim()) {
        next.security_contact = stored.security_contact.trim().slice(0, 200);
      }
      if (typeof stored.lean_mode === "boolean") next.lean_mode = stored.lean_mode;
      const rl = Number(stored.reading_level);
      if (Number.isFinite(rl)) next.reading_level = Math.min(16, Math.max(1, Math.round(rl)));
      const pw = Number(stored.page_weight_mb);
      if (Number.isFinite(pw)) next.page_weight_mb = Math.min(5, Math.max(0.2, Math.round(pw * 10) / 10));
      const sector = String(stored.sector || "").toLowerCase();
      if (sector === "public" || sector === "nonprofit" || sector === "commercial") {
        next.sector = sector;
      }
      if (Array.isArray(stored.jurisdictions)) {
        const known = POLICY.jurisdictions || {};
        next.jurisdictions = stored.jurisdictions
          .map((c) => String(c))
          .filter((c) => known[c]);
      }
      for (const flag of [
        "forms_personal_data",
        "newsletter",
        "accounts",
        "ecommerce",
        "children",
        "tracking",
        "sells_or_shares",
      ]) {
        if (typeof stored[flag] === "boolean") next[flag] = stored[flag];
      }
      if (typeof stored.preset === "string") next.preset = stored.preset;
      if (typeof stored.themeApplied === "boolean") next.themeApplied = stored.themeApplied;
    } else {
      try {
        const legacy = (localStorage.getItem(WCAG_KEY) || "").toUpperCase();
        if (legacy === "AA" || legacy === "AAA") next.wcag = legacy;
      } catch (_) {
        /* private mode */
      }
    }
    return next;
  }

  function selectedCodes() {
    const known = POLICY.jurisdictions || {};
    const out = new Set();
    for (let code of state.jurisdictions || []) {
      while (code && known[code]) {
        out.add(code);
        code = known[code].parent;
      }
    }
    return out;
  }

  function policyFlags() {
    return {
      tracking: !!state.tracking,
      marketing: !!state.sells_or_shares,
      ecommerce: !!state.ecommerce,
      accounts: !!state.accounts,
      forms: !!state.forms_personal_data,
      newsletter: !!state.newsletter,
      children: !!state.children,
      public: state.sector === "public",
      commercial: state.sector === "commercial",
    };
  }

  function requirementApplies(when, sel, fl) {
    const w = when || {};
    if (w.in && w.in.length && !w.in.some((c) => sel.has(c))) return false;
    if ((w.flags || []).some((f) => !fl[f])) return false;
    if ((w.not || []).some((f) => fl[f])) return false;
    return true;
  }

  function requiredPages() {
    const sel = selectedCodes();
    const fl = policyFlags();
    const pagesMeta = POLICY.pages || {};
    const order = Object.keys(pagesMeta);
    const out = {};
    for (const r of POLICY.requirements || []) {
      if (!requirementApplies(r.when, sel, fl)) continue;
      const page = r.page;
      if (!page) continue;
      if (!out[page] || r.severity === "fail") {
        out[page] = {
          page,
          title: (pagesMeta[page] && pagesMeta[page].title) || page,
          severity: r.severity || "fail",
          why: r.why || "",
        };
      }
    }
    return Object.values(out).sort((a, b) => {
      const ia = order.indexOf(a.page);
      const ib = order.indexOf(b.page);
      return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib);
    });
  }

  function saveState() {
    try {
      localStorage.setItem(STUDIO_KEY, JSON.stringify(state));
      localStorage.setItem(WCAG_KEY, state.wcag);
    } catch (_) {
      /* private mode */
    }
  }

  function srgbChannel(c) {
    const x = c / 255;
    return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4);
  }

  function luminance(hex) {
    const h = normHex(hex);
    if (!h) return 0;
    const r = parseInt(h.slice(1, 3), 16);
    const g = parseInt(h.slice(3, 5), 16);
    const b = parseInt(h.slice(5, 7), 16);
    return 0.2126 * srgbChannel(r) + 0.7152 * srgbChannel(g) + 0.0722 * srgbChannel(b);
  }

  function contrastRatio(a, b) {
    const L1 = luminance(a);
    const L2 = luminance(b);
    const light = Math.max(L1, L2);
    const dark = Math.min(L1, L2);
    return (light + 0.05) / (dark + 0.05);
  }

  function needFor(kind, level) {
    if (kind === "ui") return 3;
    return level === "AAA" ? 7 : 4.5;
  }

  function evaluate() {
    return PAIRS.map((pair) => {
      const fg = state.color[pair.fg];
      const bg = state.color[pair.bg];
      const ratio = contrastRatio(fg, bg);
      const need = needFor(pair.kind, state.wcag);
      return {
        ...pair,
        fg,
        bg,
        ratio,
        need,
        pass: ratio + 1e-9 >= need,
      };
    });
  }

  function allPass(results) {
    return results.every((r) => r.pass);
  }

  function hexToRgb(hex) {
    const h = normHex(hex);
    return [
      parseInt(h.slice(1, 3), 16),
      parseInt(h.slice(3, 5), 16),
      parseInt(h.slice(5, 7), 16),
    ];
  }

  function rgbToHex(r, g, b) {
    const clamp = (n) => Math.max(0, Math.min(255, Math.round(n)));
    return (
      "#" +
      [clamp(r), clamp(g), clamp(b)]
        .map((n) => n.toString(16).padStart(2, "0"))
        .join("")
    );
  }

  function rgbToHsl(r, g, b) {
    r /= 255;
    g /= 255;
    b /= 255;
    const max = Math.max(r, g, b);
    const min = Math.min(r, g, b);
    let h = 0;
    let s = 0;
    const l = (max + min) / 2;
    if (max !== min) {
      const d = max - min;
      s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
      switch (max) {
        case r:
          h = ((g - b) / d + (g < b ? 6 : 0)) / 6;
          break;
        case g:
          h = ((b - r) / d + 2) / 6;
          break;
        default:
          h = ((r - g) / d + 4) / 6;
      }
    }
    return [h, s, l];
  }

  function hslToRgb(h, s, l) {
    if (s === 0) {
      const v = Math.round(l * 255);
      return [v, v, v];
    }
    const hue2rgb = (p, q, t) => {
      let tt = t;
      if (tt < 0) tt += 1;
      if (tt > 1) tt -= 1;
      if (tt < 1 / 6) return p + (q - p) * 6 * tt;
      if (tt < 1 / 2) return q;
      if (tt < 2 / 3) return p + (q - p) * (2 / 3 - tt) * 6;
      return p;
    };
    const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
    const p = 2 * l - q;
    return [
      Math.round(hue2rgb(p, q, h + 1 / 3) * 255),
      Math.round(hue2rgb(p, q, h) * 255),
      Math.round(hue2rgb(p, q, h - 1 / 3) * 255),
    ];
  }

  function fixForeground(fg, bg, need) {
    if (contrastRatio(fg, bg) >= need) return fg;
    const black = "#000000";
    const white = "#ffffff";
    const preferDark = contrastRatio(black, bg) >= contrastRatio(white, bg);
    const [h, s, l0] = rgbToHsl(...hexToRgb(fg));
    // Preserve hue/saturation; binary-search lightness toward compliant end.
    let lo = preferDark ? 0 : l0;
    let hi = preferDark ? l0 : 1;
    let best = preferDark ? black : white;
    if (contrastRatio(best, bg) < need) return best;
    for (let i = 0; i < 28; i++) {
      const mid = (lo + hi) / 2;
      const candidate = rgbToHex(...hslToRgb(h, s, mid));
      if (contrastRatio(candidate, bg) >= need) {
        best = candidate;
        if (preferDark) lo = mid;
        else hi = mid;
      } else if (preferDark) {
        hi = mid;
      } else {
        lo = mid;
      }
    }
    return best;
  }

  function fixColors() {
    const next = clone(state.color);
    // Fix text/ui foregrounds first against their backgrounds
    for (const pair of PAIRS) {
      const need = needFor(pair.kind, state.wcag);
      if (contrastRatio(next[pair.fg], next[pair.bg]) >= need) continue;
      // Prefer adjusting foreground; for paper-on-accent keep accent and lighten paper? No — paper is shared.
      // For paper-accent, adjust accent background toward darker/lighter so paper text passes.
      if (pair.fg === "paper" && pair.bg === "accent") {
        // Darken/lighten accent while keeping hue so paper text passes.
        next.accent = fixForeground(next.accent, next.paper, need);
        // Ensure paper-on-accent also passes by further adjusting accent lightness vs paper.
        if (contrastRatio(next.paper, next.accent) < need) {
          const paperIsLight = luminance(next.paper) > 0.5;
          const [h, s] = rgbToHsl(...hexToRgb(next.accent));
          let lo = paperIsLight ? 0 : rgbToHsl(...hexToRgb(next.accent))[2];
          let hi = paperIsLight ? rgbToHsl(...hexToRgb(next.accent))[2] : 1;
          let best = next.accent;
          for (let i = 0; i < 28; i++) {
            const mid = (lo + hi) / 2;
            const candidate = rgbToHex(...hslToRgb(h, s, mid));
            if (contrastRatio(next.paper, candidate) >= need) {
              best = candidate;
              if (paperIsLight) lo = mid;
              else hi = mid;
            } else if (paperIsLight) {
              hi = mid;
            } else {
              lo = mid;
            }
          }
          next.accent = best;
        }
      } else {
        next[pair.fg] = fixForeground(next[pair.fg], next[pair.bg], need);
      }
    }
    // Re-check ink-2 / accent against possibly changed paper
    for (const pair of PAIRS) {
      const need = needFor(pair.kind, state.wcag);
      if (contrastRatio(next[pair.fg], next[pair.bg]) >= need) continue;
      if (pair.fg !== "paper") {
        next[pair.fg] = fixForeground(next[pair.fg], next[pair.bg], need);
      }
    }
    state.color = next;
  }

  function applyVars(target, colors) {
    if (!target) return;
    const map = {
      paper: ["--c-paper", "--paper", "--kc-paper"],
      ink: ["--c-ink", "--ink", "--kc-ink"],
      "ink-2": ["--c-ink-2", "--mute", "--kc-ink-2"],
      tint: ["--c-tint", "--panel", "--kc-tint"],
      accent: ["--c-accent", "--accent", "--kc-accent"],
      focus: ["--c-focus", "--kc-focus"],
    };
    for (const [key, vars] of Object.entries(map)) {
      const val = colors[key];
      for (const v of vars) target.style.setProperty(v, val);
    }
  }

  function applyToDocument() {
    applyVars(document.documentElement, state.color);
    document.documentElement.setAttribute("data-kit-wcag", state.wcag);
  }

  function syncInputs() {
    for (const key of Object.keys(state.color)) {
      const picker = document.querySelector(`[data-color="${key}"]`);
      const hex = document.querySelector(`[data-color-hex="${key}"]`);
      if (picker) picker.value = state.color[key];
      if (hex) {
        hex.value = state.color[key];
        hex.setAttribute("aria-invalid", "false");
      }
      const err = document.querySelector(`[data-hex-error="${key}"]`);
      if (err) err.hidden = true;
    }
    const site = document.querySelector('[data-pref="site_name"]');
    const lang = document.querySelector('[data-pref="lang"]');
    const siteUrl = document.querySelector('[data-pref="site_url"]');
    const security = document.querySelector('[data-pref="security_contact"]');
    const lean = document.querySelector('[data-pref="lean_mode"]');
    const reading = document.querySelector('[data-pref="reading_level"]');
    const weight = document.querySelector('[data-pref="page_weight_mb"]');
    if (site) site.value = state.site_name;
    if (lang) lang.value = state.lang === "es" ? "es" : "en";
    if (siteUrl) siteUrl.value = state.site_url;
    if (security) security.value = state.security_contact;
    if (lean) lean.checked = !!state.lean_mode;
    if (reading) reading.value = String(state.reading_level);
    if (weight) weight.value = String(state.page_weight_mb);

    const selected = new Set(state.jurisdictions || []);
    for (const el of document.querySelectorAll("[data-market]")) {
      const code = el.getAttribute("data-market");
      el.checked = selected.has(code);
    }
    for (const el of document.querySelectorAll("[data-flag]")) {
      const key = el.getAttribute("data-flag");
      if (key in state) el.checked = !!state[key];
    }
    for (const btn of document.querySelectorAll("[data-sector-set]")) {
      const on = btn.getAttribute("data-sector-set") === state.sector;
      btn.setAttribute("aria-pressed", on ? "true" : "false");
      btn.classList.toggle("is-active", on);
    }
    for (const btn of document.querySelectorAll("[data-preset]")) {
      const on = btn.getAttribute("data-preset") === state.preset;
      btn.setAttribute("aria-pressed", on ? "true" : "false");
      btn.classList.toggle("is-active", on);
    }
  }

  function paintPolicy() {
    const pages = requiredPages();
    const markets = (state.jurisdictions || []).join(", ") || "(none)";
    if (policyPagesBody) {
      if (!pages.length) {
        policyPagesBody.innerHTML =
          '<tr><td colspan="3" class="hint">No page requirements yet — select a market.</td></tr>';
      } else {
        policyPagesBody.innerHTML = pages
          .map((p) => {
            const pill =
              p.severity === "fail"
                ? '<span class="need-pill need-required">Required</span>'
                : '<span class="need-pill need-recommended">Recommended</span>';
            return (
              `<tr><td data-label="Page"><strong>${p.title}</strong> <code class="mono">${p.page}</code></td>` +
              `<td data-label="Need">${pill}</td><td class="hint" data-label="Why">${p.why || "—"}</td></tr>`
            );
          })
          .join("");
      }
    }
    const fails = pages.filter((p) => p.severity === "fail").length;
    const warns = pages.filter((p) => p.severity !== "fail").length;
    const summary = (state.jurisdictions || []).length
      ? `Markets: ${markets} · sector: ${state.sector} · ${fails} required, ${warns} recommended`
      : "Select a market to preview required pages.";
    if (policyStatus) policyStatus.textContent = summary;
    if (policyLive) {
      policyLive.textContent = (state.jurisdictions || []).length
        ? `Required pages updated: ${fails} required, ${warns} recommended.`
        : "No markets selected. Required pages stay empty until you choose one.";
    }
    if (marketCount) {
      const n = (state.jurisdictions || []).length;
      marketCount.textContent = n === 1 ? "1 market selected." : `${n} markets selected.`;
    }
    if (moreMarkets) {
      const extra = Array.from(document.querySelectorAll("[data-market-more] [data-market]")).filter(
        (el) => el.checked
      ).length;
      moreMarkets.textContent = extra ? `More markets · ${extra} selected` : "More markets";
    }
    if (mandateNote) {
      const preset = (POLICY.presets || []).find((p) => p.id === state.preset);
      mandateNote.textContent = preset && preset.deadline
        ? preset.deadline
        : "Custom brief. Markets, sector, or site duties no longer match a civic preset. Timelines are guidance only—not legal advice.";
    }
  }

  function paintWcagTable() {
    const level = state.wcag;
    const target = order[level] || 3;
    const q = (input && input.value.trim().toLowerCase()) || "";
    let shown = 0;
    for (const row of rows) {
      const lv = (row.getAttribute("data-wcag-level") || "").toUpperCase();
      const inTarget = (order[lv] || 99) <= target;
      const hay = (row.getAttribute("data-filter-row") || row.textContent || "").toLowerCase();
      const match = !q || hay.includes(q);
      const show = inTarget && match;
      row.classList.toggle("is-hidden", !show);
      if (show) shown += 1;
    }
    if (empty) empty.hidden = shown !== 0;
    if (status) {
      status.textContent =
        level === "AAA"
          ? "Target: AAA. The brief stores this level."
          : "Target: AA, the civic default. The brief stores this level.";
    }
    if (countEl) countEl.textContent = String(shown);
    for (const btn of buttons) {
      const on = btn.getAttribute("data-wcag-set") === level;
      btn.setAttribute("aria-pressed", on ? "true" : "false");
      btn.classList.toggle("is-active", on);
    }
  }

  function paintColorStatus(results) {
    for (const key of Object.keys(state.color)) {
      const el = document.querySelector(`[data-color-status="${key}"]`);
      if (!el) continue;
      const fails = results.filter((r) => {
        if (r.pass) return false;
        const pair = PAIRS.find((p) => p.id === r.id);
        if (!pair) return false;
        const adjust = pair.id === "paper-accent" ? pair.bg : pair.fg;
        return adjust === key;
      });
      el.hidden = fails.length === 0;
      el.textContent = fails.length
        ? `Fails ${state.wcag}: ${fails.map((r) => r.role).join(", ")}.`
        : "";
    }
  }

  function paintContrast(results) {
    paintColorStatus(results);
    if (!contrastBody) return;
    contrastBody.innerHTML = results
      .map((r) => {
        const ratio = r.ratio.toFixed(2) + ":1";
        const need = r.need.toFixed(1).replace(/\.0$/, "") + ":1";
        const ok = r.pass ? "Pass" : "Fail";
        const cls = r.pass ? "pass" : "fail";
        return (
          `<tr data-contrast-row="${r.id}">` +
          `<td data-label="Pair"><span class="swatch-pair" style="--sw-fg:${r.fg};--sw-bg:${r.bg}" title="${r.fg} on ${r.bg}"></span> ` +
          `<code class="mono">${r.fg}</code> / <code class="mono">${r.bg}</code></td>` +
          `<td data-label="Role">${r.role}</td>` +
          `<td class="mono" data-label="Ratio">${ratio}</td>` +
          `<td class="mono" data-label="Need">${need}</td>` +
          `<td data-label="Status"><span class="contrast-pill contrast-${cls}">${ok}</span></td>` +
          `</tr>`
        );
      })
      .join("");
  }

  function buildBrief() {
    const wcagLabel = state.wcag === "AA" ? "WCAG 2.2 AA" : "WCAG 2.2 AAA";
    const pages = requiredPages();
    return {
      project: "civic",
      site_name: state.site_name,
      site_url: state.site_url,
      lang: state.lang === "es" ? "es" : "en",
      wcag: state.wcag,
      goals: [
        "Ship a public front-end that meets the selected WCAG level",
        "Meet public-sector accessibility duties on the path to 2028",
      ],
      audience: "Residents and civic staff",
      constraints: [wcagLabel, "Public-sector accessibility readiness"],
      lean_mode: state.lean_mode,
      budget: {
        page_weight_mb: state.page_weight_mb,
        reading_level: state.reading_level,
      },
      open: [],
      compliance: {
        jurisdictions: [...(state.jurisdictions || [])],
        sector: state.sector,
        ecommerce: !!state.ecommerce,
        accounts: !!state.accounts,
        forms_personal_data: !!state.forms_personal_data,
        newsletter: !!state.newsletter,
        children: !!state.children,
        tracking: !!state.tracking,
        sells_or_shares: !!state.sells_or_shares,
        security_contact: state.security_contact,
        third_parties: [],
        pages: Object.fromEntries(pages.map((p) => [p.page, p.page])),
      },
    };
  }

  function buildChecklist() {
    const pages = requiredPages();
    const lines = [
      `# Required pages checklist — ${state.site_name}`,
      "",
      `WCAG: ${state.wcag}`,
      `Sector: ${state.sector}`,
      `Markets: ${(state.jurisdictions || []).join(", ") || "(none)"}`,
      "",
      "This list mirrors policy.py for the exported brief. Not legal advice.",
      "",
    ];
    for (const p of pages) {
      const tag = p.severity === "fail" ? "[required]" : "[recommended]";
      lines.push(`- ${tag} ${p.title} (\`${p.page}.html\`) — ${p.why || ""}`);
    }
    if (!pages.length) lines.push("- (no pages yet — select markets in Controls)");
    lines.push("");
    return lines.join("\n");
  }

  function buildTokens() {
    return {
      color: { ...state.color },
      type: {
        faces: [
          {
            family: "system-ui",
            source: "system",
            licence: "system",
            alternate: "Arial",
            role: "body",
            files: [],
          },
        ],
        scale: [14, 19, 24, 32, 48, 72],
        roles: {
          body: { size: 19, line: 1.55 },
        },
      },
      space: [8, 16, 24, 32, 48, 96],
      radius: [0, 4],
      motion: {
        durations: [150, 300],
        easing: "cubic-bezier(.2,.7,.2,1)",
        reduced: "none: instant state changes",
      },
      breakpoints: [390, 768, 1440],
    };
  }

  function buildCss() {
    const lines = [":root {"];
    for (const [k, v] of Object.entries(state.color)) {
      lines.push(`  --c-${k}: ${v};`);
    }
    lines.push("}");
    return lines.join("\n") + "\n";
  }

  function download(filename, text, type) {
    const blob = new Blob([text], { type: type || "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  function paintExport(ok, results) {
    const fails = results.filter((r) => !r.pass).map((r) => r.role);
    const marketsOk = (state.jurisdictions || []).length > 0;
    const ready = ok && marketsOk;
    for (const btn of exportBtns) {
      btn.disabled = !ready;
    }
    if (exportStatus) {
      if (!marketsOk) {
        exportStatus.textContent = "Export locked. Choose a civic preset or at least one market.";
      } else if (!ok) {
        exportStatus.textContent = `Export locked. Fix ${fails.join(", ") || "contrast"} for ${state.wcag}, or use Fix colors for target.`;
      } else {
        exportStatus.textContent = `Export ready. ${state.wcag} · ${state.sector} · ${(state.jurisdictions || []).join(", ")} · ${results.length} contrast pairs pass.`;
      }
    }
    if (bannerJump) {
      if (!marketsOk) {
        bannerJump.href = "#civic";
        bannerJump.textContent = "Choose markets";
      } else if (!ok) {
        bannerJump.href = "#appearance";
        bannerJump.textContent = "Fix colors";
      } else {
        bannerJump.href = "#export";
        bannerJump.textContent = "Go to export";
      }
    }
    if (wcagGate) {
      wcagGate.textContent = ok
        ? `Colors meet ${state.wcag}.`
        : `Colors do not meet ${state.wcag}. Failing pairs: ${fails.join(", ")}.`;
    }
    if (exportPreview) {
      exportPreview.textContent = JSON.stringify(
        {
          brief: buildBrief(),
          tokens: { color: state.color },
          required_pages: requiredPages(),
        },
        null,
        2
      );
    }
    if (banner) {
      banner.setAttribute("data-state", ready ? "ok" : "warn");
      if (bannerTitle) {
        if (!marketsOk) bannerTitle.textContent = `Contrast gates · pick markets · ${state.wcag}`;
        else if (!ok) bannerTitle.textContent = `Contrast gates · fix for ${state.wcag}`;
        else bannerTitle.textContent = `Contrast gates pass · ${state.wcag} · brief ready to export`;
      }
      if (bannerDetail) {
        if (!marketsOk) {
          bannerDetail.textContent =
            "Not a full WCAG audit. Choose a civic preset or select markets so the exported brief can require the right legal pages.";
        } else if (!ok) {
          bannerDetail.textContent = `Not a full WCAG audit. Fix or auto-correct failing pairs (${fails.join(", ")}) before exporting.`;
        } else {
          const n = requiredPages().filter((p) => p.severity === "fail").length;
          bannerDetail.textContent =
            `Not a full WCAG audit. Contrast gates passed; export includes ${n} required legal/accessibility pages for your markets — a head start on public-sector duties through 2028.`;
        }
      }
    }
  }

  function paint() {
    const results = evaluate();
    const ok = allPass(results);
    syncInputs();
    paintWcagTable();
    paintContrast(results);
    paintPolicy();
    applyVars(preview, state.color);
    paintExport(ok, results);
  }

  function applyPreset(id) {
    const preset = (POLICY.presets || []).find((p) => p.id === id);
    if (!preset) return;
    state.preset = preset.id;
    state.wcag = preset.wcag === "AAA" ? "AAA" : "AA";
    state.sector = preset.sector || "public";
    state.jurisdictions = [...(preset.jurisdictions || [])];
    state.forms_personal_data = !!preset.forms_personal_data;
    state.newsletter = !!preset.newsletter;
    state.accounts = !!preset.accounts;
    state.ecommerce = !!preset.ecommerce;
    if (preset.site_name) state.site_name = preset.site_name;
  }

  function disarmReset() {
    if (!resetArmed) return;
    resetArmed = false;
    const resetBtn = document.querySelector("[data-studio-reset]");
    if (resetBtn) resetBtn.textContent = "Reset defaults";
  }

  function commit() {
    disarmReset();
    saveState();
    paint();
  }

  // Events
  for (const btn of buttons) {
    btn.addEventListener("click", () => {
      const next = (btn.getAttribute("data-wcag-set") || "AAA").toUpperCase();
      state.wcag = next === "AA" ? "AA" : "AAA";
      state.preset = "";
      commit();
    });
  }

  for (const btn of document.querySelectorAll("[data-preset]")) {
    btn.addEventListener("click", () => {
      applyPreset(btn.getAttribute("data-preset"));
      syncInputs();
      commit();
    });
  }

  for (const btn of document.querySelectorAll("[data-sector-set]")) {
    btn.addEventListener("click", () => {
      const next = (btn.getAttribute("data-sector-set") || "public").toLowerCase();
      if (next === "public" || next === "nonprofit" || next === "commercial") {
        state.sector = next;
        state.preset = "";
        commit();
      }
    });
  }

  for (const el of document.querySelectorAll("[data-market]")) {
    el.addEventListener("change", () => {
      const selected = [];
      for (const box of document.querySelectorAll("[data-market]")) {
        if (box.checked) selected.push(box.getAttribute("data-market"));
      }
      state.jurisdictions = selected;
      state.preset = "";
      commit();
    });
  }

  for (const el of document.querySelectorAll("[data-flag]")) {
    el.addEventListener("change", () => {
      const key = el.getAttribute("data-flag");
      if (!key) return;
      state[key] = !!el.checked;
      state.preset = "";
      commit();
    });
  }

  for (const picker of document.querySelectorAll("[data-color]")) {
    picker.addEventListener("input", () => {
      const key = picker.getAttribute("data-color");
      const hx = normHex(picker.value);
      if (!key || !hx) return;
      state.color[key] = hx;
      const hex = document.querySelector(`[data-color-hex="${key}"]`);
      if (hex) hex.value = hx;
      commit();
    });
  }

  for (const hex of document.querySelectorAll("[data-color-hex]")) {
    const showHexError = (on) => {
      const key = hex.getAttribute("data-color-hex");
      const err = document.querySelector(`[data-hex-error="${key}"]`);
      hex.setAttribute("aria-invalid", on ? "true" : "false");
      if (err) err.hidden = !on;
    };
    const applyHex = () => {
      const key = hex.getAttribute("data-color-hex");
      const hx = normHex(hex.value);
      if (!key || !hx) {
        showHexError(true);
        return;
      }
      showHexError(false);
      state.color[key] = hx;
      hex.value = hx;
      const picker = document.querySelector(`[data-color="${key}"]`);
      if (picker) picker.value = hx;
      commit();
    };
    hex.addEventListener("input", () => {
      if (normHex(hex.value)) showHexError(false);
    });
    hex.addEventListener("change", applyHex);
    hex.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        applyHex();
      }
    });
  }

  const prefHandlers = {
    site_name: (el) => {
      state.site_name = (el.value || "Custom kit").trim().slice(0, 80) || "Custom kit";
    },
    lang: (el) => {
      state.lang = el.value === "es" ? "es" : "en";
    },
    site_url: (el) => {
      state.site_url = (el.value || "").trim().slice(0, 200) || "https://example.gov";
    },
    security_contact: (el) => {
      state.security_contact = (el.value || "").trim().slice(0, 200) || "mailto:security@example.gov";
    },
    lean_mode: (el) => {
      state.lean_mode = !!el.checked;
    },
    reading_level: (el) => {
      const n = Number(el.value);
      state.reading_level = Number.isFinite(n)
        ? Math.min(16, Math.max(1, Math.round(n)))
        : 8;
      el.value = String(state.reading_level);
    },
    page_weight_mb: (el) => {
      const n = Number(el.value);
      state.page_weight_mb = Number.isFinite(n)
        ? Math.min(5, Math.max(0.2, Math.round(n * 10) / 10))
        : 1.5;
      el.value = String(state.page_weight_mb);
    },
  };

  for (const el of document.querySelectorAll("[data-pref]")) {
    const key = el.getAttribute("data-pref");
    const handler = prefHandlers[key];
    if (!handler) continue;
    const evt = el.type === "checkbox" ? "change" : "change";
    el.addEventListener(evt, () => {
      handler(el);
      commit();
    });
  }

  const fixBtn = document.querySelector("[data-studio-fix]");
  if (fixBtn) {
    fixBtn.addEventListener("click", () => {
      const before = { ...state.color };
      fixColors();
      const changed = Object.keys(state.color).filter((key) => state.color[key] !== before[key]);
      syncInputs();
      commit();
      if (appearanceStatus) {
        appearanceStatus.textContent = changed.length
          ? `Adjusted ${changed
              .map((key) => `${COLOR_LABELS[key] || key} from ${before[key]} to ${state.color[key]}`)
              .join("; ")} so the pairs meet ${state.wcag}.`
          : `Colors already meet ${state.wcag}.`;
      }
    });
  }

  function clearAppliedThemeVars() {
    const root = document.documentElement;
    [
      "--c-paper",
      "--paper",
      "--kc-paper",
      "--c-ink",
      "--ink",
      "--kc-ink",
      "--c-ink-2",
      "--mute",
      "--kc-ink-2",
      "--c-tint",
      "--panel",
      "--kc-tint",
      "--c-accent",
      "--accent",
      "--kc-accent",
      "--c-focus",
      "--kc-focus",
    ].forEach((v) => root.style.removeProperty(v));
    root.removeAttribute("data-kit-theme-applied");
  }

  const applyBtn = document.querySelector("[data-studio-apply]");
  const resetBtn = document.querySelector("[data-studio-reset]");
  if (resetBtn) {
    resetBtn.addEventListener("click", () => {
      if (!resetArmed) {
        resetArmed = true;
        resetBtn.textContent = "Confirm reset";
        if (appearanceStatus) {
          appearanceStatus.textContent =
            "Reset returns colors, markets, site duties, and WCAG to US local government defaults. Choose Confirm reset to continue.";
        }
        return;
      }
      resetArmed = false;
      resetBtn.textContent = "Reset defaults";
      state = clone(DEFAULTS);
      state.themeApplied = false;
      hadStoredBrief = false;
      syncInputs();
      saveState();
      paint();
      clearAppliedThemeVars();
      document.documentElement.setAttribute("data-kit-wcag", state.wcag);
      if (applyBtn) {
        applyBtn.classList.remove("is-active");
        applyBtn.setAttribute("aria-pressed", "false");
      }
      if (appearanceStatus) {
        appearanceStatus.textContent = "Restored US local government defaults.";
      }
      if (briefMemory) briefMemory.hidden = true;
      if (applyStatus) {
        applyStatus.textContent =
          "Apply stays available after contrast passes, and carries the colors into Components.";
      }
    });
  }

  if (applyBtn) {
    applyBtn.addEventListener("click", () => {
      const results = evaluate();
      const ok = allPass(results);
      if (!ok) {
        const message =
          "Apply blocked. Fix contrast pairs for the selected WCAG level first, or use Fix colors for target.";
        if (applyStatus) applyStatus.textContent = message;
        applyBtn.classList.remove("is-active");
        applyBtn.setAttribute("aria-pressed", "false");
        return;
      }
      state.themeApplied = true;
      saveState();
      applyToDocument();
      document.documentElement.setAttribute("data-kit-theme-applied", "1");
      applyBtn.classList.add("is-active");
      applyBtn.setAttribute("aria-pressed", "true");
      const applied =
        "Theme applied to this browser session. Open Components to browse with your tokens. Use Clear session theme in the rail to undo.";
      if (applyStatus) applyStatus.textContent = applied;
    });
  }

  const downloaded = [];
  for (const btn of exportBtns) {
    btn.addEventListener("click", () => {
      if (btn.disabled) return;
      const kind = btn.getAttribute("data-export");
      let filename = "";
      if (kind === "brief") {
        filename = "brief.json";
        download(filename, JSON.stringify(buildBrief(), null, 2) + "\n");
      } else if (kind === "tokens") {
        filename = "tokens.json";
        download(filename, JSON.stringify(buildTokens(), null, 2) + "\n");
      } else if (kind === "css") {
        filename = "tokens.css";
        download(filename, buildCss(), "text/css");
      } else if (kind === "checklist") {
        filename = "pages-checklist.md";
        download(filename, buildChecklist(), "text/markdown");
      }
      if (filename && exportNote) {
        if (!downloaded.includes(filename)) downloaded.push(filename);
        exportNote.hidden = false;
        const saved = downloaded.join(", ");
        exportNote.textContent = downloaded.includes("brief.json")
          ? `Downloaded ${saved}. Put brief.json and tokens.json in projects/your-city/, then run bin/studio start your-city, bin/studio tool civic_site, and bin/studio tool build --all.`
          : `Downloaded ${saved}.`;
      }
    });
  }

  if (input) input.addEventListener("input", paintWcagTable);

  function focusHashTarget(hash) {
    const id = (hash || "").replace(/^#/, "");
    const section = id && document.getElementById(id);
    if (!section) return;
    const heading = section.querySelector("h2");
    const target = heading || section;
    if (!target.hasAttribute("tabindex")) target.setAttribute("tabindex", "-1");
    target.focus({ preventScroll: true });
  }

  for (const link of document.querySelectorAll('.studio-steps a, [data-studio-banner-jump]')) {
    link.addEventListener("click", () => {
      const hash = link.getAttribute("href") || "";
      window.setTimeout(() => focusHashTarget(hash), 0);
    });
  }

  syncInputs();
  paint();
  if (briefMemory) briefMemory.hidden = !hadStoredBrief;
  // Restore previously applied session theme on Controls itself
  try {
    const applied = localStorage.getItem(STUDIO_KEY);
    if (applied) applyToDocument();
  } catch (_) {
    /* private mode */
  }
})();
