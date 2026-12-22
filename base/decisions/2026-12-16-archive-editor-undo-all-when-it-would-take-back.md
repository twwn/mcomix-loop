---
type: Ruling
title: "Archive editor: Undo all, when it would take back changes made in the main window"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-16T21:07:53Z" }
---

The archive editor's Undo all takes back every change to the book that can be undone. When some of those changes were made in the main window before the editor opened, Undo all first asks in a message dialog, saying how many of them it would take back, with Keep them and Undo all as the answers. Keep them takes nothing back; Undo all takes back every change. When no change was made before the editor opened, Undo all takes back the changes without asking. The main window's own Undo all takes back the book's changes without asking, since it has no editor to ask from.
