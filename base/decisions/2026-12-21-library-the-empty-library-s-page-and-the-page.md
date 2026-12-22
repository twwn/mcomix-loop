---
type: Ruling
title: "Library: the empty library's page and the page without covers take a right click"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-21T06:38:32Z" }
---

A right click on the empty library's page (LibraryView._empty_library()) opens a menu of the ways out the covers' menu starts with, each while it applies: Back to the book (Escape) while a book is open under the library, Leave fullscreen in fullscreen, and Hide all, ticked, while the bars are put away; with none of them applying it opens nothing. A right click on the page saying why no cover is shown (No books match, No books in this collection) opens the covers' menu, as a click beside it does, since the page lies over the covers' place. The empty library's three buttons (Open…, Add…, Watched folders…) are laid out in a Gtk.FlowBox of up to three a line, in that order, so that in a place narrower than their row they go onto more lines and the lines above them wrap within the place instead of being cut at the window's edge; the boxes holding them take no keyboard focus, the buttons do.
