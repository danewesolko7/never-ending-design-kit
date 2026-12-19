(() => {
  const root = document;

  // Tabs
  root.querySelectorAll("[data-tabs]").forEach((tabs) => {
    const buttons = Array.from(tabs.querySelectorAll('[role="tab"]'));
    const panels = Array.from(tabs.querySelectorAll('[role="tabpanel"]'));
    const select = (btn) => {
      for (const b of buttons) {
        const on = b === btn;
        b.setAttribute("aria-selected", on ? "true" : "false");
        const panel = tabs.querySelector("#" + b.getAttribute("aria-controls"));
        if (panel) panel.hidden = !on;
      }
    };
    for (const b of buttons) b.addEventListener("click", () => select(b));
  });

  // Accordion
  root.querySelectorAll("[data-accordion]").forEach((acc) => {
    acc.querySelectorAll(".k-accordion__trigger").forEach((btn) => {
      btn.addEventListener("click", () => {
        const open = btn.getAttribute("aria-expanded") === "true";
        const panel = acc.querySelector("#" + btn.getAttribute("aria-controls"));
        btn.setAttribute("aria-expanded", open ? "false" : "true");
        if (panel) panel.hidden = open;
      });
    });
  });

  // Content switcher
  root.querySelectorAll("[data-switcher]").forEach((sw) => {
    const btns = Array.from(sw.querySelectorAll(".k-switcher__btn"));
    for (const b of btns) {
      b.addEventListener("click", () => {
        for (const x of btns) x.setAttribute("aria-pressed", x === b ? "true" : "false");
      });
    }
  });

  // Toggletip / popover / overflow / dropdown
  const bindDisclosure = (wrapSel, triggerSel, panelSel, expandedAttr = "aria-expanded") => {
    root.querySelectorAll(wrapSel).forEach((wrap) => {
      const trigger = wrap.querySelector(triggerSel);
      const panel = wrap.querySelector(panelSel);
      if (!trigger || !panel) return;
      const setOpen = (open) => {
        trigger.setAttribute(expandedAttr, open ? "true" : "false");
        panel.hidden = !open;
      };
      trigger.addEventListener("click", () => setOpen(panel.hidden));
      wrap.querySelectorAll("[data-popover-close],[data-overflow-close]").forEach((c) => {
        c.addEventListener("click", () => setOpen(false));
      });
      wrap.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && !panel.hidden) {
          e.preventDefault();
          setOpen(false);
          trigger.focus();
        }
      });
      document.addEventListener("click", (e) => {
        if (!wrap.contains(e.target)) setOpen(false);
      });
    });
  };
  bindDisclosure("[data-toggletip]", "[data-toggletip-trigger]", ".k-toggletip__panel");
  bindDisclosure("[data-popover]", "[data-popover-trigger]", "[data-popover-panel]");
  bindDisclosure("[data-overflow]", "[data-overflow-trigger]", "[data-overflow-menu]");
  bindDisclosure("[data-dropdown]", "[data-dropdown-trigger]", "[data-dropdown-list]");

  root.querySelectorAll("[data-dropdown]").forEach((dd) => {
    const trigger = dd.querySelector("[data-dropdown-trigger]");
    dd.querySelectorAll('[role="option"]').forEach((opt) => {
      opt.addEventListener("click", () => {
        dd.querySelectorAll('[role="option"]').forEach((o) => o.setAttribute("aria-selected", "false"));
        opt.setAttribute("aria-selected", "true");
        if (trigger) trigger.textContent = opt.textContent;
        const list = dd.querySelector("[data-dropdown-list]");
        if (list) list.hidden = true;
        if (trigger) trigger.setAttribute("aria-expanded", "false");
      });
    });
  });

  // Modal (demo scoped): focus trap, Escape, restore focus
  root.querySelectorAll("[data-modal-root]").forEach((box) => {
    const modal = box.querySelector("[data-modal]");
    const dialog = modal && modal.querySelector(".k-modal__dialog");
    let lastFocus = null;
    const focusables = () => {
      if (!dialog) return [];
      return Array.from(
        dialog.querySelectorAll(
          'a[href], button:not([disabled]), textarea, input:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])'
        )
      ).filter((el) => !el.hasAttribute("disabled") && el.getAttribute("aria-hidden") !== "true");
    };
    const open = (from) => {
      if (!modal) return;
      lastFocus = from || document.activeElement;
      modal.hidden = false;
      const list = focusables();
      (list[0] || dialog)?.focus();
    };
    const close = () => {
      if (!modal) return;
      modal.hidden = true;
      if (lastFocus && typeof lastFocus.focus === "function") lastFocus.focus();
      lastFocus = null;
    };
    box.querySelectorAll("[data-modal-open]").forEach((b) =>
      b.addEventListener("click", () => open(b))
    );
    box.querySelectorAll("[data-modal-close]").forEach((b) => b.addEventListener("click", close));
    modal &&
      modal.addEventListener("click", (e) => {
        if (e.target === modal) close();
      });
    document.addEventListener("keydown", (e) => {
      if (!modal || modal.hidden) return;
      if (e.key === "Escape") {
        e.preventDefault();
        close();
        return;
      }
      if (e.key !== "Tab" || !dialog) return;
      const list = focusables();
      if (!list.length) {
        e.preventDefault();
        dialog.focus();
        return;
      }
      const first = list[0];
      const last = list[list.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    });
  });

  // Tree
  root.querySelectorAll("[data-tree-toggle]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const li = btn.closest('[role="treeitem"]');
      if (!li) return;
      const group = li.querySelector(":scope > ul");
      const open = li.getAttribute("aria-expanded") === "true";
      li.setAttribute("aria-expanded", open ? "false" : "true");
      if (group) group.hidden = open;
    });
  });

  // Number steppers
  root.querySelectorAll("[data-num-delta]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const wrap = btn.closest(".k-number-wrap");
      const input = wrap && wrap.querySelector(".k-number");
      if (!input) return;
      const delta = Number(btn.getAttribute("data-num-delta") || 0);
      input.value = String((Number(input.value) || 0) + delta);
      input.dispatchEvent(new Event("input", { bubbles: true }));
    });
  });

  // Slider readout
  root.querySelectorAll("[data-slider]").forEach((input) => {
    const label = input.closest(".k-slider");
    const out = label && label.querySelector("[data-slider-val]");
    const paint = () => {
      if (out) out.textContent = input.value;
    };
    input.addEventListener("input", paint);
    paint();
  });

  // Copy
  root.querySelectorAll("[data-copy]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const sel = btn.getAttribute("data-copy");
      const el = sel && root.querySelector(sel);
      if (!el) return;
      try {
        await navigator.clipboard.writeText(el.textContent || "");
        btn.textContent = "Copied";
        setTimeout(() => {
          btn.textContent = "Copy";
        }, 1200);
      } catch (_) {
        btn.textContent = "Copy failed";
      }
    });
  });

  // Toggle aria-checked sync
  root.querySelectorAll('.k-toggle input[role="switch"]').forEach((input) => {
    const sync = () => input.setAttribute("aria-checked", input.checked ? "true" : "false");
    input.addEventListener("change", sync);
    sync();
  });

  // Password show/hide
  root.querySelectorAll("[data-password-toggle]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const wrap = btn.closest(".k-password-wrap");
      const input = wrap && wrap.querySelector("[data-password]");
      if (!input) return;
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.textContent = show ? "Hide" : "Show";
    });
  });

  // Tag remove (multiselect)
  root.querySelectorAll("[data-tag-remove]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const tag = btn.closest(".k-tag");
      if (tag) tag.remove();
    });
  });

  // Multiselect add on Enter (DOM APIs only — no HTML string injection)
  root.querySelectorAll("[data-multiselect-input]").forEach((input) => {
    input.addEventListener("keydown", (e) => {
      if (e.key !== "Enter") return;
      e.preventDefault();
      const val = (input.value || "").trim();
      if (!val) return;
      const box = input.closest(".k-multiselect__box");
      if (!box) return;
      const tag = document.createElement("span");
      tag.className = "k-tag k-tag--filter";
      tag.appendChild(document.createTextNode(val + " "));
      const close = document.createElement("button");
      close.type = "button";
      close.className = "k-tag__close";
      close.setAttribute("data-tag-remove", "");
      close.setAttribute("aria-label", "Remove " + val);
      close.textContent = "×";
      close.addEventListener("click", () => tag.remove());
      tag.appendChild(close);
      box.insertBefore(tag, input);
      input.value = "";
    });
  });

  // File list (DOM APIs only)
  root.querySelectorAll("[data-file]").forEach((file) => {
    const input = file.querySelector("[data-file-input]");
    const list = file.querySelector("[data-file-list]");
    if (!input || !list) return;
    input.addEventListener("change", () => {
      while (list.firstChild) list.removeChild(list.firstChild);
      Array.from(input.files || []).forEach((f) => {
        const li = document.createElement("li");
        const name = document.createElement("span");
        name.textContent = f.name || "file";
        const size = document.createElement("span");
        size.className = "k-helper";
        size.style.margin = "0";
        size.textContent = Math.max(1, Math.round(f.size / 1024)) + " KB";
        li.appendChild(name);
        li.appendChild(size);
        list.appendChild(li);
      });
    });
  });

  // Tree table rows
  root.querySelectorAll("[data-tree-toggle]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.getAttribute("aria-controls");
      const open = btn.getAttribute("aria-expanded") === "true";
      btn.setAttribute("aria-expanded", open ? "false" : "true");
      if (!id) return;
      root.querySelectorAll('[data-tree-parent="' + id + '"]').forEach((row) => {
        row.hidden = open;
      });
    });
  });

  // Data table selection, search, sort, and expand
  root.querySelectorAll("[data-table]").forEach((wrap) => {
    const rows = Array.from(wrap.querySelectorAll("[data-table-row]"));
    const all = wrap.querySelector("[data-table-all]");
    const count = wrap.querySelector("[data-table-count]");
    const search = wrap.querySelector("[data-table-search]");
    const status = wrap.querySelector("[data-table-status]");
    const empty = wrap.querySelector("[data-table-empty]");
    const visibleRows = () => rows.filter((r) => {
      const line = r.closest("[data-table-row-wrap]");
      return line && !line.hidden;
    });
    const paint = () => {
      const shown = visibleRows();
      const n = shown.filter((r) => r.checked).length;
      if (n) wrap.setAttribute("data-selected", "");
      else wrap.removeAttribute("data-selected");
      if (count) count.textContent = n + " selected";
      if (all) all.checked = shown.length > 0 && n === shown.length;
      if (all) all.indeterminate = n > 0 && n < shown.length;
    };
    const pageSize = Number(wrap.getAttribute("data-page-size") || 0);
    const pager = wrap.querySelector("[data-table-pager]");
    const pageMeta = wrap.querySelector("[data-table-page-meta]");
    const pageButtons = wrap.querySelector("[data-table-pages]");
    const prev = wrap.querySelector("[data-table-prev]");
    const next = wrap.querySelector("[data-table-next]");
    let page = 1;
    const detailOf = (line) =>
      line.nextElementSibling && line.nextElementSibling.classList.contains("k-table__detail")
        ? line.nextElementSibling
        : null;
    const filter = () => {
      const q = ((search && search.value) || "").trim().toLowerCase();
      const matches = [];
      wrap.querySelectorAll("[data-table-row-wrap]").forEach((line) => {
        const detail = detailOf(line);
        const text = ((line.textContent || "") + " " + ((detail && detail.textContent) || "")).toLowerCase();
        const match = !q || text.includes(q);
        if (!match) {
          const box = line.querySelector("[data-table-row]");
          if (box) box.checked = false;
          line.hidden = true;
          if (detail) detail.hidden = true;
        } else {
          matches.push(line);
        }
      });
      const pages = pageSize ? Math.max(1, Math.ceil(matches.length / pageSize) || 1) : 1;
      if (page > pages) page = pages;
      if (page < 1) page = 1;
      matches.forEach((line, index) => {
        const onPage = !pageSize || (index >= (page - 1) * pageSize && index < page * pageSize);
        const detail = detailOf(line);
        line.hidden = !onPage;
        if (detail) {
          const expand = line.querySelector("[data-table-expand]");
          const open = expand && expand.getAttribute("aria-expanded") === "true";
          detail.hidden = !onPage || !open;
        }
      });
      const shown = matches.length;
      if (empty) empty.hidden = shown !== 0;
      if (status) {
        if (!shown) status.textContent = "0 permits";
        else if (pageSize && shown > pageSize) {
          const start = (page - 1) * pageSize + 1;
          const end = Math.min(page * pageSize, shown);
          status.textContent = "Showing " + start + " to " + end + " of " + shown + " permits";
        } else status.textContent = shown === 1 ? "1 permit" : shown + " permits";
      }
      if (pager) {
        const many = pageSize && shown > pageSize;
        pager.hidden = !many;
        if (pageMeta) pageMeta.textContent = "Page " + page + " of " + pages;
        if (pageButtons) {
          pageButtons.innerHTML = "";
          for (let n = 1; n <= pages; n += 1) {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "k-btn k-btn--tertiary";
            btn.textContent = String(n);
            btn.setAttribute("aria-label", "Page " + n);
            if (n === page) btn.setAttribute("aria-current", "page");
            btn.addEventListener("click", () => {
              page = n;
              filter();
            });
            pageButtons.appendChild(btn);
          }
        }
        if (prev) prev.disabled = page <= 1;
        if (next) next.disabled = page >= pages;
      }
      paint();
    };
    rows.forEach((r) => r.addEventListener("change", paint));
    if (search) {
      search.addEventListener("input", () => {
        page = 1;
        filter();
      });
    }
    if (prev) prev.addEventListener("click", () => { page -= 1; filter(); });
    if (next) next.addEventListener("click", () => { page += 1; filter(); });
    if (all) {
      all.addEventListener("change", () => {
        visibleRows().forEach((r) => {
          r.checked = all.checked;
        });
        paint();
      });
    }
    const clear = wrap.querySelector("[data-table-clear]");
    if (clear) {
      clear.addEventListener("click", () => {
        rows.forEach((r) => {
          r.checked = false;
        });
        paint();
      });
    }
    wrap.querySelectorAll("[data-sort]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const th = btn.closest("th");
        const table = btn.closest("table");
        const tbody = table && table.tBodies[0];
        if (!th || !tbody) return;
        const index = th.cellIndex;
        const dir = th.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
        th.setAttribute("aria-sort", dir);
        const packs = [];
        const rows = Array.from(tbody.rows);
        for (let i = 0; i < rows.length; i += 1) {
          const row = rows[i];
          if (!row.hasAttribute("data-table-row-wrap")) continue;
          const next = rows[i + 1];
          const detail = next && next.classList.contains("k-table__detail") ? next : null;
          packs.push({
            row,
            detail,
            text: ((row.cells[index] && row.cells[index].textContent) || "").trim(),
          });
        }
        packs.sort((a, b) => {
          const cmp = a.text.localeCompare(b.text, undefined, { numeric: true, sensitivity: "base" });
          return dir === "ascending" ? cmp : -cmp;
        });
        packs.forEach((pack) => {
          tbody.appendChild(pack.row);
          if (pack.detail) tbody.appendChild(pack.detail);
        });
        const emptyRow = tbody.querySelector("[data-table-empty]");
        if (emptyRow) tbody.appendChild(emptyRow);
        filter();
      });
    });
    wrap.querySelectorAll("[data-table-expand]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.getAttribute("aria-controls");
        const detail = id && wrap.querySelector("#" + id);
        const open = btn.getAttribute("aria-expanded") === "true";
        btn.setAttribute("aria-expanded", open ? "false" : "true");
        btn.textContent = open ? "▸" : "▾";
        if (detail) detail.hidden = open;
      });
    });
    filter();
  });

  root.querySelectorAll("[data-ai-explain]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const panel = document.getElementById(btn.getAttribute("aria-controls") || "");
      const open = btn.getAttribute("aria-expanded") === "true";
      btn.setAttribute("aria-expanded", open ? "false" : "true");
      if (panel) panel.hidden = open;
    });
  });

  // Toast and notification dismiss
  root.querySelectorAll("[data-toast-close]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const toast = btn.closest("[data-toast]");
      if (toast) toast.remove();
    });
  });
  root.querySelectorAll("[data-notice-close]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const notice = btn.closest("[data-notice]");
      if (notice) notice.remove();
    });
  });

  // Shell panels collapse on a narrow screen only after this script runs.
  root.querySelectorAll("[data-shell]").forEach((shell) => {
    shell.classList.add("k-shell--ready");
    const menu = shell.querySelector("[data-shell-menu]");
    const panel = shell.querySelector("[data-shell-panel]");
    const sync = () => {
      if (menu) menu.setAttribute("aria-expanded", shell.classList.contains("k-shell--nav-open") ? "true" : "false");
      if (panel) panel.setAttribute("aria-expanded", shell.classList.contains("k-shell--panel-open") ? "true" : "false");
    };
    if (menu) {
      menu.addEventListener("click", () => {
        shell.classList.toggle("k-shell--nav-open");
        sync();
      });
    }
    if (panel) {
      panel.addEventListener("click", () => {
        shell.classList.toggle("k-shell--panel-open");
        sync();
      });
    }
    sync();
  });

  // Pagination demo
  root.querySelectorAll("[data-pagination]").forEach((nav) => {
    const pages = Array.from(nav.querySelectorAll("[data-page]"));
    const setPage = (n) => {
      pages.forEach((b) => {
        const on = b.getAttribute("data-page") === String(n);
        b.setAttribute("aria-current", on ? "page" : "false");
        b.classList.toggle("is-active", on);
      });
      const meta = nav.querySelector("[data-page-meta]");
      if (meta) meta.textContent = "Page " + n + " of " + pages.length;
    };
    pages.forEach((b) => b.addEventListener("click", () => setPage(b.getAttribute("data-page"))));
    const prev = nav.querySelector("[data-page-prev]");
    const next = nav.querySelector("[data-page-next]");
    if (prev) {
      prev.addEventListener("click", () => {
        const cur = pages.find((b) => b.getAttribute("aria-current") === "page");
        const i = pages.indexOf(cur);
        if (i > 0) setPage(pages[i - 1].getAttribute("data-page"));
      });
    }
    if (next) {
      next.addEventListener("click", () => {
        const cur = pages.find((b) => b.getAttribute("aria-current") === "page");
        const i = pages.indexOf(cur);
        if (i >= 0 && i < pages.length - 1) setPage(pages[i + 1].getAttribute("data-page"));
      });
    }
  });

  // Search clear
  root.querySelectorAll("[data-search-clear]").forEach((form) => {
    const input = form.querySelector("[data-search-input]");
    const btn = form.querySelector("[data-search-clear-btn]");
    if (!input || !btn) return;
    const paint = () => {
      btn.hidden = !(input.value || "").trim();
    };
    input.addEventListener("input", paint);
    btn.addEventListener("click", () => {
      input.value = "";
      paint();
      input.focus();
    });
    paint();
  });

  // Drawer
  root.querySelectorAll("[data-drawer]").forEach((rootEl) => {
    const panel = rootEl.querySelector("[data-drawer-panel]");
    const backdrop = rootEl.querySelector("[data-drawer-backdrop]");
    const setOpen = (open) => {
      if (panel) panel.hidden = !open;
      if (backdrop) backdrop.hidden = !open;
    };
    rootEl.querySelectorAll("[data-drawer-open]").forEach((b) => b.addEventListener("click", () => setOpen(true)));
    rootEl.querySelectorAll("[data-drawer-close]").forEach((b) => b.addEventListener("click", () => setOpen(false)));
    if (backdrop) backdrop.addEventListener("click", () => setOpen(false));
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && panel && !panel.hidden) setOpen(false);
    });
  });

  // Autocomplete / combobox
  root.querySelectorAll("[data-combobox]").forEach((box) => {
    const input = box.querySelector("[data-combobox-input]");
    const list = box.querySelector("[data-combobox-list]");
    if (!input || !list) return;
    const options = Array.from(list.querySelectorAll('[role="option"]'));
    const setOpen = (open) => {
      list.hidden = !open;
      input.setAttribute("aria-expanded", open ? "true" : "false");
    };
    const filter = () => {
      const q = (input.value || "").toLowerCase();
      let visible = 0;
      options.forEach((opt) => {
        const show = !q || (opt.textContent || "").toLowerCase().includes(q);
        opt.parentElement.hidden = !show;
        if (show) visible += 1;
      });
      setOpen(visible > 0);
    };
    input.addEventListener("focus", filter);
    input.addEventListener("input", filter);
    options.forEach((opt) => {
      opt.addEventListener("click", () => {
        input.value = opt.textContent || "";
        setOpen(false);
      });
    });
    document.addEventListener("click", (e) => {
      if (!box.contains(e.target)) setOpen(false);
    });
  });

  // Rating
  root.querySelectorAll("[data-rating]").forEach((group) => {
    const stars = Array.from(group.querySelectorAll("[data-star]"));
    const paint = (n) => {
      stars.forEach((s) => {
        const v = Number(s.getAttribute("data-star") || 0);
        const on = v <= n;
        s.setAttribute("aria-checked", v === n ? "true" : "false");
        s.classList.toggle("is-on", on);
      });
    };
    stars.forEach((s) => {
      s.addEventListener("click", () => paint(Number(s.getAttribute("data-star") || 0)));
    });
    const initial = stars.find((s) => s.getAttribute("aria-checked") === "true");
    paint(initial ? Number(initial.getAttribute("data-star") || 0) : 0);
  });

  // Color swatches
  root.querySelectorAll("[data-swatches]").forEach((group) => {
    const btns = Array.from(group.querySelectorAll('[role="radio"]'));
    btns.forEach((b) => {
      b.addEventListener("click", () => {
        btns.forEach((x) => x.setAttribute("aria-checked", x === b ? "true" : "false"));
      });
    });
  });

  // Selectable tiles
  root.querySelectorAll("[data-tile-select]").forEach((tile) => {
    tile.addEventListener("click", () => {
      const on = tile.getAttribute("aria-pressed") === "true";
      tile.setAttribute("aria-pressed", on ? "false" : "true");
    });
  });

  // Range slider pair
  root.querySelectorAll("[data-range]").forEach((wrap) => {
    const min = wrap.querySelector("[data-range-min]");
    const max = wrap.querySelector("[data-range-max]");
    const out = wrap.querySelector("[data-range-val]");
    const paint = () => {
      if (!min || !max) return;
      let a = Number(min.value);
      let b = Number(max.value);
      if (a > b) {
        const t = a;
        a = b;
        b = t;
        min.value = String(a);
        max.value = String(b);
      }
      if (out) out.textContent = a + "–" + b;
    };
    if (min) min.addEventListener("input", paint);
    if (max) max.addEventListener("input", paint);
    paint();
  });

  // Theme toggle label
  root.querySelectorAll("[data-theme-toggle]").forEach((input) => {
    const label = input.closest("label");
    const text = label && label.querySelector("[data-theme-label]");
    const sync = () => {
      input.setAttribute("aria-checked", input.checked ? "true" : "false");
      if (text) text.textContent = input.checked ? "Dark theme" : "Light theme";
    };
    input.addEventListener("change", sync);
    sync();
  });

  // Color picker sync
  root.querySelectorAll("[data-color-picker]").forEach((wrap) => {
    const color = wrap.querySelector("[data-color-input]");
    const hex = wrap.querySelector("[data-color-hex]");
    if (!color || !hex) return;
    color.addEventListener("input", () => {
      hex.value = color.value;
    });
    hex.addEventListener("change", () => {
      const v = (hex.value || "").trim();
      if (/^#[0-9a-fA-F]{6}$/.test(v)) color.value = v;
    });
  });

  // Copy button
  root.querySelectorAll("[data-copy]").forEach((wrap) => {
    const btn = wrap.querySelector("[data-copy-btn]");
    const val = wrap.querySelector("[data-copy-value]");
    const status = wrap.querySelector("[data-copy-status]");
    if (!btn || !val) return;
    btn.addEventListener("click", async () => {
      const text = (val.textContent || "").trim();
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(text);
        }
        if (status) status.textContent = "Copied";
        btn.textContent = "Copied";
        setTimeout(() => {
          btn.textContent = "Copy";
          if (status) status.textContent = "";
        }, 1500);
      } catch (_) {
        if (status) status.textContent = "Copy unavailable";
      }
    });
  });

  // Numeric stepper
  root.querySelectorAll("[data-stepper]").forEach((wrap) => {
    const input = wrap.querySelector("[data-stepper-input]");
    const dec = wrap.querySelector("[data-stepper-dec]");
    const inc = wrap.querySelector("[data-stepper-inc]");
    if (!input) return;
    const step = (dir) => {
      const min = Number(input.min || 0);
      const max = Number(input.max || 99);
      let n = Number(input.value || 0) + dir;
      n = Math.max(min, Math.min(max, n));
      input.value = String(n);
    };
    if (dec) dec.addEventListener("click", () => step(-1));
    if (inc) inc.addEventListener("click", () => step(1));
  });

  // Calendar day select, month change, and arrow keys
  const CAL_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  const CAL_WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  const calLabel = (year, month, day, selected) => {
    const date = new Date(year, month, day);
    const name = CAL_WEEKDAYS[date.getDay()] + " " + day + " " + CAL_MONTHS[month] + " " + year;
    return selected ? name + ", selected" : name;
  };

  const paintCalendar = (cal, year, month, selectedDay) => {
    const title = cal.querySelector(".k-calendar__title");
    const caption = cal.querySelector("caption");
    const tbody = cal.querySelector("tbody");
    if (!title || !tbody) return;
    const monthName = CAL_MONTHS[month] + " " + year;
    title.textContent = monthName;
    if (caption) caption.textContent = "Inspection dates in " + monthName;
    const first = new Date(year, month, 1).getDay();
    const last = new Date(year, month + 1, 0).getDate();
    const cells = [];
    for (let i = 0; i < first; i += 1) cells.push(null);
    for (let day = 1; day <= last; day += 1) cells.push(day);
    while (cells.length % 7) cells.push(null);
    let html = "";
    for (let i = 0; i < cells.length; i += 7) {
      html += '<tr role="row">';
      for (let j = 0; j < 7; j += 1) {
        const day = cells[i + j];
        if (!day) {
          html += '<td role="gridcell"></td>';
          continue;
        }
        const selected = day === selectedDay;
        html += '<td role="gridcell"' + (selected ? ' aria-selected="true"' : "") + ">";
        html += '<button type="button" class="k-calendar__day' + (selected ? " is-selected" : "") + '"';
        if (selected) html += ' aria-current="date"';
        html += ' aria-label="' + calLabel(year, month, day, selected) + '">' + day + "</button></td>";
      }
      html += "</tr>";
    }
    tbody.innerHTML = html;
    bindCalendarDays(cal);
  };

  const selectCalendarDay = (cal, btn) => {
    cal.querySelectorAll("[role='gridcell']").forEach((cell) => cell.removeAttribute("aria-selected"));
    cal.querySelectorAll(".k-calendar__day").forEach((day) => {
      day.classList.remove("is-selected");
      day.removeAttribute("aria-current");
      const label = day.getAttribute("aria-label") || "";
      day.setAttribute("aria-label", label.replace(/, selected$/, ""));
    });
    const cell = btn.closest("[role='gridcell']");
    if (cell) cell.setAttribute("aria-selected", "true");
    btn.classList.add("is-selected");
    btn.setAttribute("aria-current", "date");
    const label = btn.getAttribute("aria-label") || "";
    if (label && !/, selected$/.test(label)) btn.setAttribute("aria-label", label + ", selected");
    cal.dataset.calSelected = btn.textContent.trim();
  };

  const bindCalendarDays = (cal) => {
    const days = Array.from(cal.querySelectorAll(".k-calendar__day"));
    days.forEach((btn, index) => {
      btn.addEventListener("click", () => selectCalendarDay(cal, btn));
      btn.addEventListener("keydown", (event) => {
        const key = event.key;
        let next = index;
        if (key === "ArrowRight") next = Math.min(days.length - 1, index + 1);
        else if (key === "ArrowLeft") next = Math.max(0, index - 1);
        else if (key === "ArrowDown") next = Math.min(days.length - 1, index + 7);
        else if (key === "ArrowUp") next = Math.max(0, index - 7);
        else if (key === "Home" || key === "End") {
          const row = btn.closest("tr");
          const rowDays = row ? Array.from(row.querySelectorAll(".k-calendar__day")) : [];
          if (!rowDays.length) return;
          event.preventDefault();
          (key === "Home" ? rowDays[0] : rowDays[rowDays.length - 1]).focus();
          return;
        }
        else return;
        event.preventDefault();
        days[next].focus();
      });
      btn.addEventListener("focus", () => {
        btn.scrollIntoView({ block: "nearest", inline: "nearest" });
      });
    });
  };

  root.querySelectorAll("[data-calendar]").forEach((cal) => {
    const title = cal.querySelector(".k-calendar__title");
    const prev = cal.querySelector("[data-cal-prev]");
    const next = cal.querySelector("[data-cal-next]");
    let year = 2026;
    let month = 11;
    const selected = cal.querySelector(".k-calendar__day.is-selected");
    cal.dataset.calSelected = selected ? selected.textContent.trim() : "1";
    bindCalendarDays(cal);
    const shift = (delta) => {
      month += delta;
      if (month < 0) {
        month = 11;
        year -= 1;
      } else if (month > 11) {
        month = 0;
        year += 1;
      }
      const last = new Date(year, month + 1, 0).getDate();
      const keep = Math.min(Number(cal.dataset.calSelected || 1), last);
      paintCalendar(cal, year, month, keep);
      const focusDay = cal.querySelector(".k-calendar__day.is-selected") || cal.querySelector(".k-calendar__day");
      if (focusDay) focusDay.focus();
    };
    if (prev) prev.addEventListener("click", () => shift(-1));
    if (next) next.addEventListener("click", () => shift(1));
    if (title && !title.id) title.id = "demo-cal-title";
  });

  // Date range: show an error when the end is before the start
  root.querySelectorAll("[data-date-range]").forEach((wrap) => {
    const start = wrap.querySelector("[data-range-start]");
    const end = wrap.querySelector("[data-range-end]");
    const err = wrap.querySelector("#dr-err") || wrap.querySelector(".k-helper--error");
    if (!start || !end || !err) return;
    const check = () => {
      const startVal = start.value;
      const endVal = end.value;
      const invalid = Boolean(startVal && endVal && endVal < startVal);
      err.hidden = !invalid;
      if (invalid) {
        end.setAttribute("aria-invalid", "true");
        end.classList.add("k-input--error");
        const described = (end.getAttribute("aria-describedby") || "").split(/\s+/).filter(Boolean);
        if (err.id && described.indexOf(err.id) === -1) described.push(err.id);
        end.setAttribute("aria-describedby", described.join(" "));
      } else {
        end.removeAttribute("aria-invalid");
        end.classList.remove("k-input--error");
        if (err.id) {
          const described = (end.getAttribute("aria-describedby") || "").split(/\s+/).filter((id) => id && id !== err.id);
          if (described.length) end.setAttribute("aria-describedby", described.join(" "));
          else end.removeAttribute("aria-describedby");
        }
      }
    };
    start.addEventListener("input", check);
    start.addEventListener("change", check);
    end.addEventListener("input", check);
    end.addEventListener("change", check);
    wrap.addEventListener("submit", (event) => {
      check();
      if (!err.hidden) event.preventDefault();
    });
    check();
  });

  // Context menu
  root.querySelectorAll("[data-context]").forEach((wrap) => {
    const open = wrap.querySelector("[data-context-open]");
    const menu = wrap.querySelector("[data-context-menu]");
    if (!open || !menu) return;
    const setOpen = (on) => {
      menu.hidden = !on;
    };
    open.addEventListener("click", () => setOpen(menu.hidden));
    menu.querySelectorAll('[role="menuitem"]').forEach((item) => {
      item.addEventListener("click", () => setOpen(false));
    });
    document.addEventListener("click", (e) => {
      if (!wrap.contains(e.target)) setOpen(false);
    });
  });

  // Carousel
  root.querySelectorAll("[data-carousel]").forEach((wrap) => {
    const track = wrap.querySelector("[data-carousel-track]");
    const slides = Array.from(wrap.querySelectorAll("[data-carousel-slide]"));
    const status = wrap.querySelector("[data-carousel-status]");
    const prev = wrap.querySelector("[data-carousel-prev]");
    const next = wrap.querySelector("[data-carousel-next]");
    let i = 0;
    const paint = () => {
      if (track) track.style.transform = "translateX(-" + i * 100 + "%)";
      slides.forEach((s, idx) => s.setAttribute("aria-hidden", idx === i ? "false" : "true"));
      if (status) status.textContent = i + 1 + " / " + slides.length;
    };
    if (prev) prev.addEventListener("click", () => {
      i = (i - 1 + slides.length) % slides.length;
      paint();
    });
    if (next) next.addEventListener("click", () => {
      i = (i + 1) % slides.length;
      paint();
    });
    paint();
  });

  // Command palette
  root.querySelectorAll("[data-cmd]").forEach((wrap) => {
    const panel = wrap.querySelector("[data-cmd-panel]");
    const backdrop = wrap.querySelector("[data-cmd-backdrop]");
    const input = wrap.querySelector("[data-cmd-input]");
    const options = panel ? Array.from(panel.querySelectorAll('[role="option"]')) : [];
    const setOpen = (on) => {
      if (panel) panel.hidden = !on;
      if (backdrop) backdrop.hidden = !on;
      if (on && input) {
        input.value = "";
        options.forEach((opt) => {
          const li = opt.closest("li");
          if (li) li.hidden = false;
        });
        input.focus();
      }
    };
    const filter = () => {
      const q = (input && input.value ? input.value : "").toLowerCase();
      options.forEach((opt) => {
        const show = !q || (opt.textContent || "").toLowerCase().includes(q);
        const li = opt.closest("li");
        if (li) li.hidden = !show;
      });
    };
    wrap.querySelectorAll("[data-cmd-open]").forEach((b) => b.addEventListener("click", () => setOpen(true)));
    if (backdrop) backdrop.addEventListener("click", () => setOpen(false));
    if (input) input.addEventListener("input", filter);
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && panel && !panel.hidden) setOpen(false);
    });
    options.forEach((opt) => {
      opt.addEventListener("click", () => setOpen(false));
    });
  });

  // Wizard
  root.querySelectorAll("[data-wizard]").forEach((wrap) => {
    const steps = Array.from(wrap.querySelectorAll("[data-wizard-steps] li"));
    const panel = wrap.querySelector("[data-wizard-panel]");
    const back = wrap.querySelector("[data-wizard-back]");
    const next = wrap.querySelector("[data-wizard-next]");
    const panels = [
      { label: "Email", id: "wiz-email", type: "email", value: "alex@example.com" },
      { label: "Display name", id: "wiz-name", type: "text", value: "Alex" },
      { label: "Review", id: "wiz-review", type: "text", value: "Ready to submit", readonly: true },
    ];
    let i = Math.max(
      0,
      steps.findIndex((s) => s.getAttribute("data-state") === "current")
    );
    const paint = () => {
      steps.forEach((s, idx) => {
        s.setAttribute("data-state", idx < i ? "complete" : idx === i ? "current" : "future");
        const dot = s.querySelector(".k-progress-steps__dot");
        if (dot) dot.textContent = idx < i ? "✓" : String(idx + 1);
      });
      if (panel) {
        while (panel.firstChild) panel.removeChild(panel.firstChild);
        const conf = panels[i] || panels[0];
        const lab = document.createElement("label");
        lab.className = "k-label";
        lab.setAttribute("for", conf.id);
        lab.textContent = conf.label;
        const input = document.createElement("input");
        input.className = "k-input";
        input.id = conf.id;
        input.type = conf.type;
        input.value = conf.value;
        if (conf.readonly) input.readOnly = true;
        panel.appendChild(lab);
        panel.appendChild(input);
      }
      if (back) back.disabled = i === 0;
      if (next) next.textContent = i >= panels.length - 1 ? "Finish" : "Continue";
    };
    if (back) back.addEventListener("click", () => {
      if (i > 0) {
        i -= 1;
        paint();
      }
    });
    if (next) next.addEventListener("click", () => {
      if (i < panels.length - 1) {
        i += 1;
        paint();
      }
    });
    paint();
  });

  // PIN input advance
  root.querySelectorAll("[data-pin]").forEach((wrap) => {
    const cells = Array.from(wrap.querySelectorAll("[data-pin-cell]"));
    cells.forEach((cell, idx) => {
      cell.addEventListener("input", () => {
        cell.value = (cell.value || "").replace(/\D/g, "").slice(0, 1);
        if (cell.value && cells[idx + 1]) cells[idx + 1].focus();
      });
      cell.addEventListener("keydown", (e) => {
        if (e.key === "Backspace" && !cell.value && cells[idx - 1]) cells[idx - 1].focus();
      });
    });
  });

  // Transfer list
  root.querySelectorAll("[data-transfer]").forEach((wrap) => {
    const from = wrap.querySelector("[data-transfer-from]");
    const to = wrap.querySelector("[data-transfer-to]");
    const add = wrap.querySelector("[data-transfer-add]");
    const remove = wrap.querySelector("[data-transfer-remove]");
    const move = (src, dst) => {
      if (!src || !dst) return;
      Array.from(src.querySelectorAll('input[type="checkbox"]:checked')).forEach((cb) => {
        const li = cb.closest("li");
        if (!li) return;
        cb.checked = false;
        dst.appendChild(li);
      });
    };
    if (add) add.addEventListener("click", () => move(from, to));
    if (remove) remove.addEventListener("click", () => move(to, from));
  });

  // Splitter (keyboard + drag)
  root.querySelectorAll("[data-splitter]").forEach((wrap) => {
    const handle = wrap.querySelector("[data-splitter-handle]");
    if (!handle) return;
    const setPct = (pct) => {
      pct = Math.max(20, Math.min(80, pct));
      wrap.style.gridTemplateColumns = pct + "% 6px 1fr";
      handle.setAttribute("aria-valuenow", String(Math.round(pct)));
    };
    handle.addEventListener("keydown", (e) => {
      const cur = Number(handle.getAttribute("aria-valuenow") || 40);
      if (e.key === "ArrowLeft") {
        e.preventDefault();
        setPct(cur - 5);
      }
      if (e.key === "ArrowRight") {
        e.preventDefault();
        setPct(cur + 5);
      }
    });
    handle.addEventListener("pointerdown", (e) => {
      handle.setPointerCapture(e.pointerId);
      const onMove = (ev) => {
        const rect = wrap.getBoundingClientRect();
        const pct = ((ev.clientX - rect.left) / rect.width) * 100;
        setPct(pct);
      };
      const onUp = () => {
        handle.releasePointerCapture(e.pointerId);
        handle.removeEventListener("pointermove", onMove);
        handle.removeEventListener("pointerup", onUp);
      };
      handle.addEventListener("pointermove", onMove);
      handle.addEventListener("pointerup", onUp);
    });
  });

  // Character count
  root.querySelectorAll("[data-char-count]").forEach((wrap) => {
    const field = wrap.querySelector("textarea, input");
    const out = wrap.querySelector("[aria-live]");
    if (!field || !out) return;
    const max = Number(field.getAttribute("maxlength") || 0);
    const sync = () => {
      const left = Math.max(0, max - field.value.length);
      out.textContent = left === 1 ? "You have 1 character remaining" : `You have ${left} characters remaining`;
    };
    field.addEventListener("input", sync);
    sync();
  });

  root.querySelectorAll("[data-indeterminate]").forEach((box) => {
    box.indeterminate = true;
  });

  root.querySelectorAll("[data-autogrow]").forEach((field) => {
    const grow = () => {
      field.style.height = "auto";
      field.style.height = field.scrollHeight + "px";
    };
    field.addEventListener("input", grow);
    grow();
  });

  root.querySelectorAll("[data-toggle-btn]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const on = btn.getAttribute("aria-pressed") === "true";
      btn.setAttribute("aria-pressed", on ? "false" : "true");
    });
  });

  root.querySelectorAll("[data-scroll-top]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const region = btn.closest("[data-scroll-region]");
      if (region) region.scrollTo({ top: 0, behavior: "smooth" });
    });
  });

  root.querySelectorAll("[data-strength]").forEach((field) => {
    const bars = field.parentElement.querySelectorAll(".k-strength span");
    const sync = () => {
      const n = Math.min(4, Math.floor(field.value.length / 3));
      bars.forEach((bar, i) => bar.classList.toggle("is-on", i < n));
    };
    field.addEventListener("input", sync);
  });

  root.querySelectorAll("[data-inline-edit]").forEach((wrap) => {
    const view = wrap.querySelector("[data-inline-view]");
    const form = wrap.querySelector("[data-inline-form]");
    const start = wrap.querySelector("[data-inline-start]");
    const save = wrap.querySelector("[data-inline-save]");
    const input = form && form.querySelector("input");
    if (!view || !form || !start || !save || !input) return;
    start.addEventListener("click", () => {
      form.hidden = false;
      start.hidden = true;
      view.hidden = true;
      input.focus();
    });
    save.addEventListener("click", () => {
      view.textContent = input.value;
      form.hidden = true;
      start.hidden = false;
      view.hidden = false;
    });
  });

  root.querySelectorAll("[data-load-more]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const wrap = btn.closest("[data-load-more-wrap]") || btn.parentElement;
      wrap.querySelectorAll("[data-load-more-extra]").forEach((item) => {
        item.hidden = false;
      });
      const status = wrap.querySelector("[data-load-more-status]");
      if (status) status.textContent = "Showing 4 of 4";
      const progress = wrap.querySelector(".k-progress");
      if (progress) progress.style.setProperty("--k-progress", "100%");
      const bar = wrap.querySelector("[data-load-more-bar]");
      if (bar) bar.setAttribute("aria-valuenow", "4");
      btn.textContent = "All items loaded";
      btn.disabled = true;
    });
  });
})();
