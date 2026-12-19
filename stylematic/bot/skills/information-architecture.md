---
description: Use when the kit explorer catalog changes, or when components are hard to find, sit in the wrong group, or lose layer navigation while scrolling.
---

# Explorer information architecture

Delegate explorer organization to the `information-architect` subagent. The role write-up is `agents/information-architect.md`.

## When to use

- Catalog entries were added, renamed, or grouped.
- A layer page is hard to scan, or a component is in the wrong layer.
- Layer or group navigation disappears while scrolling the catalog.
- The user asks whether the explorer organization is clear.

## What organized means

Each primary component sits on one atomic layer and in one group. Groups match what a civic staff member looks for, including lists, tables, and cards. Layer links and the groups on the open layer stay visible while the page scrolls. Placeholder demo links do not jump the page to the top.

## Kit-dev

Explorer source lives in `engine/components/catalog.json`, `engine/tools/explorer.py`, and `engine/explorer/`. Rebuild with `python3 engine/tools/explorer.py --build`. Do not treat this as a studio stage, and do not call `studio_gate` `decide`.
