---
type: Technique
title: "GTK popovers: where a menu opens, and how tall"
tags: [code, gtk, testing]
sources:
  - { resource: "repo:mcomix/widgets.py" }
  - { resource: "repo:test/test_menus.py" }
generated: { by: mcomix-loop/claude, at: "2026-11-24T00:30:00+01:00" }
---
Found while fixing the right-click menu that scrolled (ab47d205). widgets.popup_at() opens every right-click menu in MComix.

**Position decides what GTK may do to fit a popover on the screen.** For a position on the vertical axis (TOP, BOTTOM) GTK 4.24 allows flipping to the other side and resizing, but no slide along that axis. A menu taller than the room on either side of the pointer is therefore cut to the room below it and scrolls. Under Xvfb at 1280x1024, a 600-pixel window with the pointer near its bottom gave 579 pixels for a page menu that wants 709. For RIGHT with valign START, GTK allows FLIP_X, SLIDE_Y and RESIZE_Y. The menu's top-left corner sits at the pointer, GTK slides the menu up as far as it has to, and it flips left at the screen's right edge.

**A GtkPopoverMenu's separators come from an idle.** GtkMenuSectionBox adds the lines between sections in an idle after the menu is built or after items are hidden or shown. A menu built and popped up in the same turn is measured without them: 618 pixels for 709. GTK does not make the popover taller once they arrive. Popping up from an idle of lower priority than GTK's (GLib.PRIORITY_DEFAULT_IDLE + 10) measures the menu complete.

**How to test it.** See RightClickMenuHeightTest in test/test_menus.py:
- `hold_open(popover)`, then the show call;
- `wait_for(lambda: popover.get_mapped() and popover.get_height() > 0)`, then `pump()`;
- compare `popover.get_height()` with `popover.measure(Gtk.Orientation.VERTICAL, -1)[1]`;
- skip when the monitor is not natural + 100 pixels high.

`get_height()` reads 0 until the popover is mapped. A test that asserts `get_visible()` right after a show call now needs `wait_for`.

Re-check: put `ab47d205~1:mcomix/widgets.py` in place and run `pytest test/test_menus.py -k RightClickMenuHeight` under xvfb-run. It fails with 709 != 618 and 709 != 579.
