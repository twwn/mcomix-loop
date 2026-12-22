---
type: Ruling
title: "A right click on the menubar or the toolbar opens the bars' menu"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T20:23:38Z" }
replaces: [2026-12-20-a-right-click-on-the-menubar-or-the-toolbar]
---

A right click (Gdk.BUTTON_SECONDARY) on the menubar or the toolbar opens a menu of the bars at the pointer: Menubar, Toolbar, Statusbar, Scrollbars, Thumbnails, then Hide all, the same items as View > Toolbars, from one layout (_BARS in ui.py), with their keys shown. It is how a single bar is put away or brought back where it is: the menubar, toolbar, statusbar and scrollbars have no default key, and with the menubar hidden View > Toolbars is otherwise in the page's right-click menu only. No default key is given to the toolbar: there is no GNOME convention for one, and Hide all (I, CTRL+M) puts every bar away and brings them back.
