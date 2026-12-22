---
type: Technique
title: "An interface review: screenshots, one brief, five reviewers, checked in the main thread"
tags: [gtk]
sources:
  - { resource: "repo:mcomix/ui.py" }
  - { resource: "repo:mcomix/page_panel.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-20T17:39:07Z" }
---

- **What worked (2026-12-20, at bf0d4f26).** The user's interface review ran five reviewer subagents (opus, max effort) together, one area each: main window, library, archive editor, Enhance card with Preferences and the dialogs, and the decisions. They returned 22, 26, 22, 29 and 25 findings in 15-32 minutes, about 40% of a 5-hour window in all with the main thread's checking. The material and results are in STATE/scratch/ui-review/ while its leads are open.
- **Give every reviewer the same brief file** (common.md there): read only; no running MComix and no git; the screenshots' list; what to judge; the answer format `N. [severity] [category] path:line - finding. Why. Proposal. (against ruling …)`; at most 40 findings plus five lines on what was found sound. Per area: its files, its manual pages and its rulings (`okf.py rulings --full <word>` filtered by keyword into rulings-<area>.txt). Leaving out the commit messages' reasons kept the review unanchored: the decisions reviewer got the unruled decisions as bare facts (decisions-e.md).
- **Screenshots come from one sealed probe** (shots.py there), run under `xvfb-run -s "-screen 0 1920x1080x24"` with LANG=C.UTF-8: the book, each menu bar menu opened by a real xdotool click on its title (the menu bar's children walked, each one's centre from `compute_bounds(window)`), the page menu, each panel, the empty first start and each Preferences tab. 48 s for all. Under Xvfb without a compositor a popover draws on a black rectangle; that is not a finding. The docs' AVIF pictures convert with `avifdec` for the reviewers to compare.
- **For the library's move, the old code helps the reviewer**: the files of the window that went, from the commit before (`git show <commit>^:<path>` into old-library/), let the reviewer list what moved over and what was dropped.
- (corrected at d680609d) **A finding about look or placement is checked for its weight too**, not only for being true: the harm it claims measured, the fix's costs weighed on every criterion in [UI placement and look: weigh every criterion, measure the harm, check GTK's own widget, render it before deciding](ui-placement-weigh-every-criterion-measure-the-harm-render-it.md). Finding e10, true but never weighed, cost three placements of the library's search field. The brief for the next review asks each reviewer to give, for such a finding, the measured harm and the criteria the proposal trades.
- **Checking in the main thread** is reading each cited line; two findings needed a run, done with probes on MComixTest (focus_probe.py, shift_key_probe.py). Grep REJECTED for each area first: one finding had already been disproved by a test, another's dead method is kept for the tests. Reviewers overlap (the shared remembered answer was found by three of five); merge under the first id and keep the extra evidence each adds.
