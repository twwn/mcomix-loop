---
type: Ruling
title: "A right click on the menubar or the toolbar opens the bars' menu"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T19:26:35Z" }
---

A right click (Gdk.BUTTON_SECONDARY) on the menubar or the toolbar opens a menu of the bars at the pointer: Menubar, Toolbar, Statusbar, Scrollbars, Thumbnails, then Hide all, the same items as View > Toolbars, from one layout (_BARS in ui.py), with their keys shown. It is how the toolbar is put away where it is, since the toolbar, statusbar and scrollbars have no default key, and with the menubar hidden View > Toolbars is otherwise reached only through CTRL+M. No default key is given to the toolbar: there is no GNOME convention for one, and Hide all stays one state, so CTRL+M while Hide all is on ends it for every bar rather than showing the menubar alone.
