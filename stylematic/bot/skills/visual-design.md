---
description: Use when the kit explorer catalog changes, or when component, template, or page demos need a visual consistency review against the civic baseline.
---

# Explorer visual design

Delegate explorer visual review to the `visual-designer` subagent. The role write-up is `agents/visual-designer.md`.

## When to use

- New catalog entries appear on the Components pages.
- A demo looks unfinished next to the older civic specimens.
- The user asks whether the explorer visual design is consistent.

## What consistent means

Compare against Button, forms, alerts, site shell, department hub, civic home, and services. Specimens use kit classes, the civic type and accent, 44px targets, and a plain demo panel. Template and page frames include a bar, main content, and footer.

## Kit-dev

Explorer source lives in `engine/components/`. Generated pages under `engine/explorer/` are rebuilt with `python3 engine/tools/explorer.py --build`. Do not treat this as a studio stage, and do not call `studio_gate` `decide`.
