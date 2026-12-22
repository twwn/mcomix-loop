---
type: Technique
title: "GTK console warnings: the suite hides them; run it with -s, and trap one for its stacks"
tags: [gtk]
sources:
  - { resource: "repo:test/__init__.py" }
  - { resource: "repo:mcomix/library/view.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-20T20:38:49Z" }
---

# GTK console warnings: the suite hides them; run it with -s, and trap one for its stacks

- **The gates never show a Gtk-WARNING**: pytest captures fd 2 and prints it only for a failing test, so a warning the user sees on the console at every layout ("Trying to measure GtkOverlay 0x... for width of 0, but it needs at least 58") passes every gate. To see them, run the suite with `-s` under the usual sealed xvfb-run line, output to a file under SCRATCH, and `grep -c 'Gtk-WARNING'`: `python3 -m pytest test/ -q -p no:cacheprovider -n 8 -s > out.txt 2>&1` (2026-12-20: 45 "Trying to measure GtkOverlay" lines and two harmless recently-used.xbel ones in 40 s). Strip addresses and times (`sed 's/0x[0-9a-f]*/0x/; s/[0-9][0-9]:[0-9][0-9]:[0-9.]*//'`) and `sort | uniq -c` to group them.
- **Which test emits it**: per file with `-p no:xdist -s`, counting; then `-v -s` on the file and `grep -oE 'test_[a-z_]+\.py::[A-Za-z_]+::[a-z0-9_]+|<the warning>' | uniq -c` puts each warning under the test that printed it.
- **A log handler does not see it**: GTK 4 logs through g_log_structured, so `GLib.log_set_handler('Gtk', LEVEL_WARNING, ...)` catches nothing; a writer function (`GLib.log_set_writer_func`) can be set only once per process and would hold every later test in the worker. A regression test asserts the invariant whose breach GTK warns of (for the overlay warning: the widget's minimum width covers its children's), and the `-s` count, zero after the fix, goes in the commit message.
- **The Python stack**: a temporary test module under test/ that calls `faulthandler.register(signal.SIGTRAP, file=sys.stderr)` and reuses the emitting test (`class Probe(TheClass): test_x = TheClass.test_x`), run with `G_DEBUG=fatal-warnings`: the first warning raises SIGTRAP and faulthandler prints the Python frames (it was a `pump()` after showing the library). Delete the module afterwards.
- **The C stack**: the same run under `gdb -q -batch -ex 'set debuginfod enabled off' -ex run -ex 'bt 40' --args python3 -m pytest <test> -p no:xdist -s`, with `DEBUGINFOD_URLS=` and `G_DEBUG=fatal-warnings`, inside the sealed xvfb-run, `timeout -k 5 90`. Arch's GTK has no debug symbols, but the exported names (gtk_widget_allocate, g_signal_emit_by_name, gtk_widget_get_preferred_size, gtk_layout_manager_measure, gtk_widget_measure) were enough to read the path.
- **What it found (2026-12-20)**: GtkOverlay's default get-child-position places an overlay child (a panel over the pages) by gtk_widget_get_preferred_size, which measures its height at its minimum width. A Gtk.Paned whose end child may shrink (shrink-end-child, on by default) leaves that child out of its minimum width, so the child was measured at width 0 at every layout. `shrink_end_child=False` fixed it; a child that may be wider than a narrow window then needs a minimum of its own that is small (a Gtk.ScrolledWindow with an automatic horizontal scrollbar rather than NEVER, whose minimum is its content's).
- **Reproducing by hand failed**: window sizes, pane positions and Hide all in a probe printed nothing, since the warning needs the overlay to place the panel again with the split's position past its minimum; the suite's own tests reached it at once. Run the suite with -s before building a probe.
