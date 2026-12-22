---
type: Ruling
title: Menus keep their items on short screens; GTK scrolls them
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-21T05:25:30Z" }
---

The menubar's menus and the page's right-click menu keep their items and their nesting whatever the screen's height. On a screen too short for a menu (the File menu needs about 730 pixels), GTK's popover scrolls it. Items are not gathered into extra submenus to shorten a menu for short screens: that costs every reader a level to spare a scroll on 600-pixel screens, and every item that falls out of sight there has its key (Quit is CTRL+Q).
