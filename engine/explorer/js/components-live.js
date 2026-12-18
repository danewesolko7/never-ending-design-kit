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

  // Modal (demo scoped)
  root.querySelectorAll("[data-modal-root]").forEach((box) => {
    const modal = box.querySelector("[data-modal]");
    const dialog = modal && modal.querySelector(".k-modal__dialog");
    const open = () => {
      if (!modal) return;
      modal.hidden = false;
      dialog && dialog.focus();
    };
    const close = () => {
      if (!modal) return;
      modal.hidden = true;
    };
    box.querySelectorAll("[data-modal-open]").forEach((b) => b.addEventListener("click", open));
    box.querySelectorAll("[data-modal-close]").forEach((b) => b.addEventListener("click", close));
    modal &&
      modal.addEventListener("click", (e) => {
        if (e.target === modal) close();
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

  // Data table selection + expand
  root.querySelectorAll("[data-table]").forEach((wrap) => {
    const rows = Array.from(wrap.querySelectorAll("[data-table-row]"));
    const all = wrap.querySelector("[data-table-all]");
    const count = wrap.querySelector("[data-table-count]");
    const paint = () => {
      const n = rows.filter((r) => r.checked).length;
      if (n) wrap.setAttribute("data-selected", "");
      else wrap.removeAttribute("data-selected");
      if (count) count.textContent = n + " selected";
      if (all) all.checked = n > 0 && n === rows.length;
      if (all) all.indeterminate = n > 0 && n < rows.length;
    };
    rows.forEach((r) => r.addEventListener("change", paint));
    if (all) {
      all.addEventListener("change", () => {
        rows.forEach((r) => {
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
    paint();
  });

  // Toast dismiss
  root.querySelectorAll("[data-toast-close]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const toast = btn.closest("[data-toast]");
      if (toast) toast.remove();
    });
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
})();
