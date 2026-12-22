---
type: Ruling
title: "Archive editor page grid: Alt with the arrows, Home and End moves the selected pages; Ctrl with the arrows is GTK's"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T14:08:16Z" }
replaces: [2026-12-17-archive-editor-page-grid-ctrl-left-and-ctrl]
---

In the archive editor's page grid, Alt+Left and Alt+Right move the selected pages one place earlier or later in the book, in reading order, as Alt+Left and Alt+Right move covers in the library. Alt+Up and Alt+Down move them one row of the grid up or down, a row being as many places as the grid's width holds at the time of the key press, and at least one. Alt+Home and Alt+End move them to the first and last place. A move stops at the first or last place: Up from the first row and Down past the last place change nothing, and a block of selected pages stops with its last page at the last place. Ctrl with the arrows stays GTK's: it moves the focus without changing the selection, and Ctrl+Space adds or removes the focused page, so pages far apart can be gathered by keyboard.
