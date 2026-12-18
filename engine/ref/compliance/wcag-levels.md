## WCAG levels (brief.wcag)
brief.json `"wcag": "AA" | "AAA"`. Omit the field or set AAA: the kit target. Set AA only when the CD accepts the AA floor (every listed law's minimum). comply.py fails any other value.

What changes in this kit:

- **axe tags (pass.py → probe.js):** both levels run A and AA tags (wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa). AAA also runs wcag2aaa. That pulls in enhanced contrast (axe color-contrast-enhanced / 1.4.6) and the other AAA rules axe covers.
- **Contrast:** AA uses minimum contrast (axe color-contrast / 1.4.3). AAA adds enhanced contrast. designmd.py and the colour floor state body and large-text ratios for each level; colours live in tokens and CSS only.
- **Reading level:** AAA criterion 3.1.5. pass.py always grades copy (Flesch-Kincaid) against budget.reading_level; at AAA that grade is evidence on the conformance report. Keep reading_level in the brief either way.
- **Report:** comply.py --report writes acr.md with criteria through the brief's level only (A+AA, or A+AA+AAA).
- **Still always on:** 44px targets, focus, reflow at 320, text spacing, keyboard, reduced motion, widows and the craft floors. AA does not turn those off.

See wcag22.json for each criterion and which kit check (if any) supplies automated evidence.
