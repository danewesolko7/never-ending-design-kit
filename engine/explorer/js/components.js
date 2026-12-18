(() => {
  const cards = Array.from(document.querySelectorAll("[data-comp-card]"));
  const empty = document.querySelector("[data-comp-empty]");
  const countEl = document.querySelector("[data-comp-count]");
  const input = document.querySelector("[data-comp-filter]");
  const layerBtns = Array.from(document.querySelectorAll("[data-comp-layer]"));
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
