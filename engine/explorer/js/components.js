(() => {
  const cards = Array.from(document.querySelectorAll("[data-comp-card]"));
  if (!cards.length) {
    // Groups index filter on overview
    const rows = Array.from(document.querySelectorAll("tbody tr[data-filter-row]"));
    const input = document.querySelector("[data-filter]");
    if (!input || !rows.length) return;
    const paintRows = () => {
      const q = (input.value.trim() || "").toLowerCase();
      for (const row of rows) {
        const hay = (row.getAttribute("data-filter-row") || row.textContent || "").toLowerCase();
        row.hidden = Boolean(q) && !hay.includes(q);
      }
    };
    input.addEventListener("input", paintRows);
    return;
  }

  const empty = document.querySelector("[data-comp-empty]");
  const countEl = document.querySelector("[data-comp-count]");
  const input = document.querySelector("[data-comp-filter]");
  const layerBtns = Array.from(document.querySelectorAll("[data-comp-layer]"));
  const groups = Array.from(document.querySelectorAll(".ia-group"));
  let layer = "all";

  const paint = () => {
    const q = (input && input.value.trim().toLowerCase()) || "";
    let shown = 0;
    for (const card of cards) {
      const lv = (card.getAttribute("data-layer") || "").toLowerCase();
      const hay = (card.getAttribute("data-filter-row") || card.textContent || "").toLowerCase();
      const layerOk = layer === "all" || lv === layer;
      const match = !q || hay.includes(q);
      const show = layerOk && match;
      card.hidden = !show;
      if (show) shown += 1;
    }
    for (const section of groups) {
      const visible = Array.from(section.querySelectorAll("[data-comp-card]")).some((c) => !c.hidden);
      section.hidden = !visible;
    }
    if (empty) empty.hidden = shown > 0;
    if (countEl) countEl.textContent = String(shown);
    for (const btn of layerBtns) {
      const on = (btn.getAttribute("data-comp-layer") || "") === layer;
      btn.setAttribute("aria-pressed", on ? "true" : "false");
      btn.classList.toggle("is-active", on);
    }
  };

  for (const btn of layerBtns) {
    btn.addEventListener("click", () => {
      layer = (btn.getAttribute("data-comp-layer") || "all").toLowerCase();
      paint();
    });
  }
  if (input) input.addEventListener("input", paint);
  paint();
})();
