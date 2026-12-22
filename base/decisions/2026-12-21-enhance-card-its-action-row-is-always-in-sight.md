---
type: Ruling
title: "Enhance card: its action row is always in sight"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-21T06:21:29Z" }
---

The Enhance card (enhance_panel.EnhancePanel) keeps its title row above and its Reset, Revert and Save row below the controls, outside the part that scrolls: where the pages are shorter than the card, only the histogram, the Logarithmic scale check button, the sliders and the two check buttons scroll, between those two rows. The buttons that keep or undo the values are what a short window must not hide. The scrolled part keeps GTK's overlay scrollbar, which takes no width; a classic scrollbar would narrow the controls under it, since the card is as wide as they are, and the row cut through above the buttons and the overlay scrollbar under the pointer show that more follows. The histogram keeps its size inside the scrolled part.
