(() => {
  const navToggle = document.querySelector("[data-nav-toggle]");
  const rail = document.getElementById("explorer-rail");
  const backdrop = document.querySelector("[data-nav-backdrop]");
  const mobileNav = window.matchMedia("(max-width: 860px)");

  function navFocusables() {
    const items = [];
    if (navToggle) items.push(navToggle);
    if (!rail) return items;
    return items.concat(
      Array.from(rail.querySelectorAll('a[href], button:not([disabled]), summary')).filter(
        (el) => el.offsetParent !== null || el === document.activeElement
      )
    );
  }

  function syncRailInert() {
    if (!rail) return;
    const hide = mobileNav.matches && !document.body.classList.contains("nav-open");
    rail.toggleAttribute("inert", hide);
    if (hide) rail.setAttribute("aria-hidden", "true");
    else rail.removeAttribute("aria-hidden");
  }

  function setNavOpen(open) {
    if (!navToggle || !rail) return;
    const next = Boolean(open) && mobileNav.matches;
    document.body.classList.toggle("nav-open", next);
    navToggle.setAttribute("aria-expanded", next ? "true" : "false");
    navToggle.textContent = next ? "Close" : "Menu";
    if (backdrop) backdrop.hidden = !next;
    rail.toggleAttribute("data-open", next);
    syncRailInert();
    if (next) {
      const first = navFocusables()[0];
      if (first) first.focus();
    }
  }

  if (navToggle && rail) {
    navToggle.addEventListener("click", () => {
      setNavOpen(navToggle.getAttribute("aria-expanded") !== "true");
    });
    if (backdrop) {
      backdrop.addEventListener("click", () => {
        setNavOpen(false);
        navToggle.focus();
      });
    }
    document.addEventListener("keydown", (event) => {
      if (!document.body.classList.contains("nav-open")) return;
      if (event.key === "Escape") {
        event.preventDefault();
        setNavOpen(false);
        navToggle.focus();
        return;
      }
      if (event.key !== "Tab") return;
      const items = navFocusables();
      if (!items.length) return;
      const first = items[0];
      const last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    });
    rail.addEventListener("click", (event) => {
      const link = event.target.closest("a[href]");
      if (link && mobileNav.matches) setNavOpen(false);
    });
    const onViewport = () => {
      if (!mobileNav.matches) setNavOpen(false);
      else syncRailInert();
    };
    if (mobileNav.addEventListener) mobileNav.addEventListener("change", onViewport);
    else mobileNav.addListener(onViewport);
    syncRailInert();
  }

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

  function syncCatalogChrome() {
    const mobileBar = document.querySelector(".mobile-bar");
    const mobileVisible = mobileBar && getComputedStyle(mobileBar).display !== "none";
    const mobileH = mobileVisible ? mobileBar.offsetHeight : 0;
    const root = document.documentElement;
    root.style.setProperty("--scroll-pad", mobileH + 12 + "px");
    root.style.scrollPaddingTop = mobileH + 12 + "px";
  }

  syncCatalogChrome();
  window.addEventListener("resize", syncCatalogChrome);
  window.addEventListener("load", syncCatalogChrome);

  function markComponentNav() {
    const path = location.pathname;
    const links = Array.from(document.querySelectorAll(".rail .subnav a[href]"));
    for (const link of links) {
      const href = link.getAttribute("href") || "";
      if (href === path) {
        link.setAttribute("aria-current", "page");
        let node = link.parentElement;
        while (node && node !== rail) {
          if (node.tagName === "DETAILS") node.open = true;
          node = node.parentElement;
        }
        link.scrollIntoView({ block: "nearest" });
      } else {
        link.removeAttribute("aria-current");
      }
    }
  }

  function bindComponentNav() {
    const navFilter = document.querySelector("[data-component-nav-filter]");
    if (!navFilter || navFilter.dataset.bound === "1") return;
    navFilter.dataset.bound = "1";
    const applyNavFilter = () => {
      const links = Array.from(document.querySelectorAll("[data-component-nav]"));
      const q = navFilter.value.trim().toLowerCase();
      for (const link of links) {
        const hay = (link.textContent || "").toLowerCase() + " " + (link.getAttribute("data-component-nav") || "");
        link.hidden = Boolean(q) && !hay.includes(q);
      }
      for (const group of document.querySelectorAll(".subnav-group, .subnav-layer")) {
        const any = Array.from(group.querySelectorAll("[data-component-nav]")).some((link) => !link.hidden);
        group.hidden = Boolean(q) && !any;
        if (q && any) group.open = true;
      }
    };
    navFilter.addEventListener("input", applyNavFilter);
  }

  const navSlot = document.querySelector("[data-component-nav-slot]");
  if (navSlot) {
    fetch("/component-nav.html")
      .then((res) => (res.ok ? res.text() : Promise.reject()))
      .then((html) => {
        navSlot.innerHTML = html;
        markComponentNav();
        bindComponentNav();
      })
      .catch(() => {
        navSlot.innerHTML = '<p class="meta"><a href="/components.html">Browse every component</a></p>';
      });
  }

  document.addEventListener("click", (event) => {
    const link = event.target.closest("a[href]");
    if (!link || event.defaultPrevented || event.button !== 0) return;
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const href = link.getAttribute("href") || "";
    if (href === "#" || href === "" || link.hasAttribute("data-specimen-link")) {
      event.preventDefault();
      return;
    }
    if (!href.startsWith("#") || link.classList.contains("explorer-skip")) return;
    const id = decodeURIComponent(href.slice(1));
    if (!id || !document.getElementById(id)) event.preventDefault();
  });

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
