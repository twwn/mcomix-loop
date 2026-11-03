---
type: Ruling
title: Delete where the trash refuses the file
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-10-05T14:55:41Z" }
---

Where GLib is known to refuse to trash a file (such as on a bind mount), Delete in the main window and remove-and-delete in the library ask the permanent-deletion question at once, before anything is closed, and never remember its answer. A refusal not foreseen is answered afterwards with Cancel, the default, and a destructive "Delete Permanently", as Nautilus does. "Move to Trash" is a suggested-action (blue) button, "Delete Permanently" a destructive-action (red) one.
