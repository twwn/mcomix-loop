---
type: Ruling
title: "Printing offers a tab of MComix's own in GTK's print dialog, with a preview"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-11T22:01:45Z" }
---

Printing stays on Gtk.PrintOperation and GTK's print dialog, so that native printing on Windows is kept, and adds a tab of MComix's own to that dialog (create-custom-widget). The tab chooses what to print (the view as shown, the current page, or a range of the book's pages), how many pages go on one sheet (one page, two facing pages in the reading direction, or the spread as shown), how a page fits the sheet (whole page, fill the width, actual size), and shows a live thumbnail of the first sheet. The number of sheets is set from the choice, so GTK's own page ranges and copies keep working. There is no print window of MComix's own beside GTK's dialog.
