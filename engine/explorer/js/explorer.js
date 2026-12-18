(() => {
  // Apply customized kit theme from Controls across the explorer — only when
  // the user explicitly applied a contrast-safe theme (themeApplied).
  const STUDIO_KEY = "kit-explorer-studio";
  const THEME_VARS = [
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
  ];

  function clearTheme() {
    const root = document.documentElement;
    THEME_VARS.forEach((v) => root.style.removeProperty(v));
    root.removeAttribute("data-kit-theme-applied");
    try {
      const raw = localStorage.getItem(STUDIO_KEY);
      if (!raw) return;
      const studio = JSON.parse(raw);
      if (studio && typeof studio === "object") {
        studio.themeApplied = false;
        localStorage.setItem(STUDIO_KEY, JSON.stringify(studio));
      }
    } catch (_) {
      /* private mode / bad JSON */
    }
  }

  try {
    const raw = localStorage.getItem(STUDIO_KEY);
    if (raw) {
      const studio = JSON.parse(raw);
      const color = studio && studio.color;
      if (studio && studio.themeApplied && color && typeof color === "object") {
        const root = document.documentElement;
        const map = {
          paper: ["--c-paper", "--paper", "--kc-paper"],
          ink: ["--c-ink", "--ink", "--kc-ink"],
          "ink-2": ["--c-ink-2", "--mute", "--kc-ink-2"],
          tint: ["--c-tint", "--panel", "--kc-tint"],
          accent: ["--c-accent", "--accent", "--kc-accent"],
          focus: ["--c-focus", "--kc-focus"],
        };
        for (const [key, vars] of Object.entries(map)) {
          const val = color[key];
          if (typeof val !== "string" || !/^#[0-9A-Fa-f]{6}$/.test(val)) continue;
          for (const v of vars) root.style.setProperty(v, val);
        }
        if (studio.wcag === "AA" || studio.wcag === "AAA") {
          root.setAttribute("data-kit-wcag", studio.wcag);
        }
        root.setAttribute("data-kit-theme-applied", "1");
      }
    }
  } catch (_) {
    /* private mode / bad JSON */
  }

  const clearBtn = document.querySelector("[data-clear-theme]");
  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      clearTheme();
      clearBtn.textContent = "Session theme cleared";
      window.setTimeout(() => {
        clearBtn.textContent = "Clear session theme";
      }, 2000);
    });
  }

  const input = document.querySelector("[data-filter]");
  // controls.js owns the criteria table: WCAG level and this search box together.
  // Running the generic filter here re-shows every text hit, including AAA rows
  // the AA target just hid (on load and on each keystroke).
  if (!input || document.querySelector("[data-wcag-set]")) return;

  const rows = Array.from(document.querySelectorAll("[data-filter-row]"));
  const empty = document.querySelector("[data-filter-empty]");
  const chips = Array.from(document.querySelectorAll("[data-filter-chip]"));

  const apply = () => {
    const q = input.value.trim().toLowerCase();
    let shown = 0;
    for (const row of rows) {
      const hay = (row.getAttribute("data-filter-row") || row.textContent || "").toLowerCase();
      const match = !q || hay.includes(q);
      row.classList.toggle("is-hidden", !match);
      if (match) shown += 1;
    }
    if (empty) empty.hidden = shown !== 0;
    for (const chip of chips) {
      const val = (chip.getAttribute("data-filter-chip") || "").toLowerCase();
      const active = val ? q === val : !q;
      chip.setAttribute("aria-pressed", active ? "true" : "false");
    }
  };

  input.addEventListener("input", apply);
  for (const chip of chips) {
    chip.addEventListener("click", () => {
      input.value = chip.getAttribute("data-filter-chip") || "";
      apply();
      input.focus();
    });
  }
  apply();
})();
