---
type: Ruling
title: "Status bar: a narrow bar drops whole fields before a name is cut below about 20 characters"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-21T07:04:39Z" }
replaces: [2026-12-21-status-bar-a-narrow-bar-drops-whole-fields]
---

Where the status bar is too narrow for every field it shows at full width, the book's name and the page's file name are cut short in the middle, and numbers (page number, book number, page size and scale, file size, date) are never cut while a field can still go. Each name keeps at least about 20 characters (_Field.LEGIBLE, in the font's average character width) or all of itself if shorter. Where the fields would not fit at that, whole fields are left out, in this order: date modified, page file size, page file name, book number in folder; the separator before a field goes with it. The page number, page size and scale, and book name stay, and only once all four have gone are they cut further, as a box cuts its children. The fields' right-click menu keeps each field's tick: a field left out for room is shown again as the bar widens. Halving the room round the separators when short of room was weighed and not done: it changes the bar's look with the window's width and frees about 80 pixels at most, while a name cut to a few letters of each end identifies nothing.
