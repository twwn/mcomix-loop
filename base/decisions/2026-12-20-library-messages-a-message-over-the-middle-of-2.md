---
type: Ruling
title: "Library messages: a message over the middle of the covers' bottom, its text selectable, held while the pointer or the keyboard is in it"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T21:16:29Z" }
replaces: [2026-12-20-library-messages-a-message-over-the-middle-of]
---

What the library has done (books added, removed, joined or relocated, a scan started or its report) is said in a message lying over the covers, centred at their bottom, as wide as its text up to about sixty characters and wrapped beyond, with a solid ground, rounded corners, a shadow and an icon-only close button (tooltip Close). It moves no cover, slides up as it comes, and shows in fullscreen, where the status bar is hidden. Its text can be selected and copied (by the mouse, CTRL+C or its context menu), since it names the books and folders that could not be added. It goes after five seconds or by its close button, but not while the pointer is over it or the keyboard is in it, as a libadwaita toast is held: the five seconds start again when both have left. A message that says what could not be done (a write the library's file refused, books not added or not moved to the trash, a collection name refused, a command that could not run, a scan report naming books or folders that could not be read) stays until it is closed or the library is left. A message said while the pages have their place waits for the library to be shown. The status bar keeps the line on the books selected or on show, and shows, while books or a collection are dragged over the collections, what the drop would do. Reason: the bottom centre is where MComix shows its own messages over the pages and where GNOME's toasts go, and it is away from the search field at the top.
