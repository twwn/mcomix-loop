---
type: Ruling
title: "Printing: a Print window of MComix' own comes before the desktop's print dialog"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-12T13:20:23Z" }
replaces: [2026-12-11-printing-offers-a-tab-of-mcomix-s-own-in-gtk-s]
---

File → Print… first opens a Print window of MComix' own. It chooses what to print (the view as shown, the current page, or a range of the book's pages), how many pages go on one sheet (one page, two facing pages in the reading direction, or the spread as shown), and how a page fits the sheet (whole page, fill the width, actual size), and shows a live preview of the first sheet. Its Print button then opens the desktop's print dialog through Gtk.PrintOperation, which chooses the printer, copies and paper, and prints the sheets the window chose. This works the same on every desktop, through the print portal, in the Flatpak and on Windows. No tab is added to GTK's print dialog, because a print dialog shown by the portal leaves out an application's own tabs.
