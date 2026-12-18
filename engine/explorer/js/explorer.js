(() => {
  const input = document.querySelector("[data-filter]");
  if (!input) return;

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
