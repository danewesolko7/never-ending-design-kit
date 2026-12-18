(() => {
  const STUDIO_KEY = "kit-explorer-studio";
  const WCAG_KEY = "kit-explorer-wcag";
  const order = { A: 1, AA: 2, AAA: 3 };

  const DEFAULTS = {
    wcag: "AAA",
    color: {
      paper: "#ffffff",
      ink: "#16191d",
      "ink-2": "#454b52",
      tint: "#eef1ee",
      accent: "#1f4d3a",
      focus: "#16191d",
    },
    site_name: "Custom kit",
    lean_mode: true,
    reading_level: 9,
    page_weight_mb: 1.5,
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
  const contrastBody = document.querySelector("[data-contrast-body]");
  const banner = document.querySelector("[data-studio-banner]");
  const bannerTitle = document.querySelector("[data-studio-banner-title]");
  const bannerDetail = document.querySelector("[data-studio-banner-detail]");
  const preview = document.querySelector("[data-studio-preview]");
  const exportStatus = document.querySelector("[data-export-status]");
  const exportPreview = document.querySelector("[data-export-preview]");
  const exportBtns = Array.from(document.querySelectorAll("[data-export]"));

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
      if (typeof stored.lean_mode === "boolean") next.lean_mode = stored.lean_mode;
      const rl = Number(stored.reading_level);
      if (Number.isFinite(rl)) next.reading_level = Math.min(16, Math.max(1, Math.round(rl)));
      const pw = Number(stored.page_weight_mb);
      if (Number.isFinite(pw)) next.page_weight_mb = Math.min(5, Math.max(0.2, Math.round(pw * 10) / 10));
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
      if (hex) hex.value = state.color[key];
    }
    const site = document.querySelector('[data-pref="site_name"]');
    const lean = document.querySelector('[data-pref="lean_mode"]');
    const reading = document.querySelector('[data-pref="reading_level"]');
    const weight = document.querySelector('[data-pref="page_weight_mb"]');
    if (site) site.value = state.site_name;
    if (lean) lean.checked = !!state.lean_mode;
    if (reading) reading.value = String(state.reading_level);
    if (weight) weight.value = String(state.page_weight_mb);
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
    if (status) {
      status.textContent =
        level === "AAA"
          ? 'Target: AAA (kit default) · brief.json → "wcag": "AAA"'
          : 'Target: AA · brief.json → "wcag": "AA"';
    }
    if (countEl) countEl.textContent = String(shown);
    for (const btn of buttons) {
      const on = btn.getAttribute("data-wcag-set") === level;
      btn.setAttribute("aria-pressed", on ? "true" : "false");
      btn.classList.toggle("is-active", on);
    }
  }

  function paintContrast(results) {
    if (!contrastBody) return;
    contrastBody.innerHTML = results
      .map((r) => {
        const ratio = r.ratio.toFixed(2) + ":1";
        const need = r.need.toFixed(1).replace(/\.0$/, "") + ":1";
        const ok = r.pass ? "Pass" : "Fail";
        const cls = r.pass ? "pass" : "fail";
        return (
          `<tr data-contrast-row="${r.id}">` +
          `<td><span class="swatch-pair" style="--sw-fg:${r.fg};--sw-bg:${r.bg}" title="${r.fg} on ${r.bg}"></span> ` +
          `<code class="mono">${r.fg}</code> / <code class="mono">${r.bg}</code></td>` +
          `<td>${r.role}</td>` +
          `<td class="mono">${ratio}</td>` +
          `<td class="mono">${need}</td>` +
          `<td><span class="contrast-pill contrast-${cls}">${ok}</span></td>` +
          `</tr>`
        );
      })
      .join("");
  }

  function buildBrief() {
    const wcagLabel = state.wcag === "AA" ? "WCAG 2.2 AA" : "WCAG 2.2 AAA";
    return {
      project: "custom",
      site_name: state.site_name,
      lang: "en",
      wcag: state.wcag,
      constraints: [wcagLabel],
      lean_mode: state.lean_mode,
      budget: {
        page_weight_mb: state.page_weight_mb,
        reading_level: state.reading_level,
      },
      open: [],
      compliance: {
        jurisdictions: [],
        sector: "public",
        ecommerce: false,
        accounts: false,
        forms_personal_data: false,
        newsletter: false,
        children: false,
        sells_or_shares: false,
        third_parties: [],
      },
    };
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
    for (const btn of exportBtns) {
      btn.disabled = !ok;
    }
    if (exportStatus) {
      exportStatus.textContent = ok
        ? `Export unlocked · ${state.wcag} contrast gates passed · ${results.length} pairs checked`
        : `Export locked · failing: ${fails.join(", ") || "contrast"}`;
    }
    if (exportPreview) {
      exportPreview.textContent = JSON.stringify(
        { brief: buildBrief(), tokens: { color: state.color } },
        null,
        2
      );
    }
    if (banner) {
      banner.setAttribute("data-state", ok ? "ok" : "fail");
      if (bannerTitle) {
        bannerTitle.textContent = ok
          ? `Compliant for ${state.wcag}`
          : `Not yet ${state.wcag}-safe`;
      }
      if (bannerDetail) {
        bannerDetail.textContent = ok
          ? state.wcag === "AAA"
            ? "All required contrast pairs meet enhanced contrast (1.4.6). Export is unlocked."
            : "All required contrast pairs meet minimum contrast (1.4.3 / 1.4.11). Export is unlocked."
          : `Fix or auto-correct failing pairs (${fails.join(", ")}) before exporting.`;
      }
    }
  }

  function paint() {
    const results = evaluate();
    const ok = allPass(results);
    paintWcagTable();
    paintContrast(results);
    applyVars(preview, state.color);
    paintExport(ok, results);
  }

  function commit() {
    saveState();
    paint();
  }

  // Events
  for (const btn of buttons) {
    btn.addEventListener("click", () => {
      const next = (btn.getAttribute("data-wcag-set") || "AAA").toUpperCase();
      state.wcag = next === "AA" ? "AA" : "AAA";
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
    const applyHex = () => {
      const key = hex.getAttribute("data-color-hex");
      const hx = normHex(hex.value);
      if (!key || !hx) {
        hex.value = state.color[key] || "";
        return;
      }
      state.color[key] = hx;
      const picker = document.querySelector(`[data-color="${key}"]`);
      if (picker) picker.value = hx;
      commit();
    };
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
    lean_mode: (el) => {
      state.lean_mode = !!el.checked;
    },
    reading_level: (el) => {
      const n = Number(el.value);
      state.reading_level = Number.isFinite(n)
        ? Math.min(16, Math.max(1, Math.round(n)))
        : 9;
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
      fixColors();
      syncInputs();
      commit();
    });
  }

  const resetBtn = document.querySelector("[data-studio-reset]");
  if (resetBtn) {
    resetBtn.addEventListener("click", () => {
      state = clone(DEFAULTS);
      syncInputs();
      commit();
      applyToDocument();
    });
  }

  const applyBtn = document.querySelector("[data-studio-apply]");
  if (applyBtn) {
    applyBtn.addEventListener("click", () => {
      saveState();
      applyToDocument();
      applyBtn.classList.add("is-active");
      applyBtn.setAttribute("aria-pressed", "true");
      if (exportStatus) {
        exportStatus.textContent =
          "Theme applied to this browser session. Open Components to browse with your tokens.";
      }
    });
  }

  for (const btn of exportBtns) {
    btn.addEventListener("click", () => {
      if (btn.disabled) return;
      const kind = btn.getAttribute("data-export");
      if (kind === "brief") {
        download("brief.json", JSON.stringify(buildBrief(), null, 2) + "\n");
      } else if (kind === "tokens") {
        download("tokens.json", JSON.stringify(buildTokens(), null, 2) + "\n");
      } else if (kind === "css") {
        download("tokens.css", buildCss(), "text/css");
      }
    });
  }

  if (input) input.addEventListener("input", paintWcagTable);

  syncInputs();
  paint();
  // Restore previously applied session theme on Controls itself
  try {
    const applied = localStorage.getItem(STUDIO_KEY);
    if (applied) applyToDocument();
  } catch (_) {
    /* private mode */
  }
})();
