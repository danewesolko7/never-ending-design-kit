(() => {
  const KEY = "kit-explorer-wcag";
  const order = { A: 1, AA: 2, AAA: 3 };
  const buttons = Array.from(document.querySelectorAll("[data-wcag-set]"));
  const status = document.querySelector("[data-wcag-status]");
  const countEl = document.querySelector("[data-wcag-count]");
  const rows = Array.from(document.querySelectorAll("#wcag-table [data-wcag-level]"));
  const input = document.querySelector("[data-filter]");

  const readLevel = () => {
    try {
      const v = (localStorage.getItem(KEY) || "AAA").toUpperCase();
      return v === "AA" || v === "AAA" ? v : "AAA";
    } catch (_) {
      return "AAA";
    }
  };

  const paint = () => {
    const level = readLevel();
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
  };

  for (const btn of buttons) {
    btn.addEventListener("click", () => {
      const next = (btn.getAttribute("data-wcag-set") || "AAA").toUpperCase();
      try {
        localStorage.setItem(KEY, next === "AA" ? "AA" : "AAA");
      } catch (_) {
        /* private mode */
      }
      paint();
    });
  }
  if (input) input.addEventListener("input", paint);
  paint();
})();
