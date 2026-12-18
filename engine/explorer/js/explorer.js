(() => {
  const input = document.querySelector("[data-filter]");
  if (!input) return;

  const rows = Array.from(document.querySelectorAll("[data-filter-row]"));
  const empty = document.querySelector("[data-filter-empty]");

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
  };

  input.addEventListener("input", apply);
  apply();
})();
