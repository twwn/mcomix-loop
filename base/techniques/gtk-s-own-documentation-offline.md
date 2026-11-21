---
type: Technique
title: "GTK's own documentation, offline"
tags: [gtk]
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-11-19T02:40:00Z" }
---

`/usr/share/gir-1.0/Gtk-4.0.gir` carries every doc string GTK's introspection data was built from, and answers what a property or method actually promises when PyGObject's `find_property(...).get_blurb()` returns None (it does for most of GTK 4.22). Properties appear once per class, so find the class first:

    awk -v L=<line> 'NR<=L && /<class name=/ {c=$0} NR==L {print c; exit}' \
        /usr/share/gir-1.0/Gtk-4.0.gir

after `grep -n 'name="single-click-activate"'` has given the lines. The `filename=` attribute on each `<doc>` names the C file it came from, which tells ListView's copy from GridView's and ColumnView's.

- (added at 7ceb48e3) **Which attributes a Gio.Menu item can carry into a GTK 4 popover**: the PopoverMenu class doc lists them, `awk '/<class name="PopoverMenu"/{f=1} f&&/<doc /{p=1} p{print} /<\/doc>/&&p{exit}' /usr/share/gir-1.0/Gtk-4.0.gir | sed -n '/attributes are used when constructing menu items/,/accelerators/p'`. At GTK 4.24: label, use-markup, action, target, icon, verb-icon, submenu-action, hidden-when, custom (plus the accel the item may set). There is no tooltip: the library's menus carried seventeen translated tooltips GTK 3 had shown and nothing showed since the port (7ceb48e3).
- (added at 775fa1e4) **A setter that may only repeat GTK 4's default is proved so by the suite, not by reading.** GTK 3 made widgets hidden and the port turned each show() into set_visible(True); GTK 3's set_alignment(x, 0.5) became set_xalign/set_yalign(0.5). To show one is a no-op: replace each call with a line that appends `'<file>:<line> %s' % widget.get_<property>()` to a file under SCRATCH, run the suite, `sort | uniq -c` the file: every site hit, every value already the default, and the suite passing without the calls (ef7b8f51: 3,882 hits of set_visible over 8 sites; 775fa1e4: 173 of set_resizable over 6). Read GTK's default from a bare widget under Xvfb (`Gtk.Scale().get_draw_value()` printed False, so that call is not a default). set_hexpand(False) is never a no-op: it sets hexpand-set, which stops a child's expand from reaching the parent.
- (added at dc40cc4f) **Finding the setters that may repeat a default, all at once:** `grep -rhoE "\.set_[a-z_]+\((True|False|0|-1|None|0\.0|1\.0|0\.5|Gtk\.[A-Za-z]+\.[A-Z_]+|Pango\.[A-Za-z]+\.[A-Z_]+)\)" mcomix/ | sort | uniq -c | sort -rn` tallies every setter given a literal; a two-argument one (set_policy) needs its own grep. Read each candidate's default from a bare widget, then prove the sites with the logging probe above (dc40cc4f: ScrolledWindow.set_policy(AUTOMATIC, AUTOMATIC), 1,008 calls).
