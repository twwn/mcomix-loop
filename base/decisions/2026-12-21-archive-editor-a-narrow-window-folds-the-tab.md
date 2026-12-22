---
type: Ruling
title: "Archive editor: a narrow window folds the tab row's buttons into the Undo arrow"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-21T06:30:05Z" }
---

The archive editor's tab row (edit_panel.EditPanel: Import… at its start; the Undo split button, Close, Save as… and Save at its end) is narrower than the pages: where the pages are narrower than the row, its buttons fold into the menu of the Undo button's arrow, Import… first, then Save as…, then Close, and come back, the last folded first, once they fit. Undo, its arrow and Save stay in the row. The folded items follow Undo all and Redo in that menu, in their own section, in the order Import…, Save as…, Close. The editor is a panel laid over the pages, which GTK lays out at its own width however narrow the window is, so the end of the row, Save first, went past the window's edge with nothing to say so. Holding the window at the row's width while the editor is shown (Gtk.Overlay.set_measure_overlay) was declined: the row needs 722 px in English, wider than half of a 1366 px screen, and the window's own minimum is far smaller. Below the width of the tabs, Undo and Save (about 420 px in English), the row is still cut.
