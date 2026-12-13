---
type: Technique
title: "GTK sort keys: Gtk.ColumnViewSorter has none, and changed() keeps the old keys"
tags: [gtk]
sources:
  - { resource: "repo:mcomix/file_browser.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-12T23:55:14Z" }
---

# GTK sort keys: Gtk.ColumnViewSorter has none, and changed() keeps the old keys

`Gtk.SortListModel` sorts fast only when every sorter in its chain provides sort keys: then each item's key is made once and the keys are compared in C. A sorter without keys makes the model compare item pairs, calling the sorter (and any Python in it) for every comparison.

Which sorters have keys (GTK 4.24, measured by counting the calls of a Python key function over 2000 items in random order):

- `Gtk.StringSorter` or `Gtk.NumericSorter` over a `Gtk.ClosureExpression`: 2000 calls, one per item.
- `Gtk.MultiSorter` of two such: 4000 calls.
- `Gtk.ColumnViewSorter` (what `Gtk.ColumnView.get_sorter()` returns) whose column holds such a sorter: 38,692 calls. **It has no keys**, so putting it in a `Gtk.MultiSorter` makes the whole chain compare pairs. In the file browser that made a 10,000-file folder slower with closure sorters (810 ms) than with `Gtk.CustomSorter` (650 ms).
- `Gtk.CustomSorter`: no keys, a Python call for every comparison (240,518 for 10,000 files in random order).

How the file browser does it (cc88e795): the list model's sorter is a `Gtk.MultiSorter` the browser builds itself (`_sort_by_heading()`) from the column view's primary column and order, rebuilt on the column view sorter's `changed`. The columns keep their own sorters only so that their headings can be clicked. Descending text: a `Gtk.StringSorter` cannot reverse, so the key text's UTF-8 bytes are turned round (`backwards_text()`); numbers use `Gtk.NumericSorter`'s `sort-order`.

**`changed()` does not remake keys.** When a sorter emits `changed`, `Gtk.SortListModel` asks it for keys again and, if the new keys are "compatible" with the old ones (same sorter kind, same expression), keeps the key values it already made and only re-sorts. A key whose value depends on outside state (a preference, a flag of the browser) therefore goes stale: the folders-first toggle stopped moving folders. Change such a key by setting a new sorter on the model (`set_sorter()`, which makes the keys afresh), or by a new expression.

PyGObject before 3.48 cannot build a `Gtk.ClosureExpression` (`TypeError: No means to translate argument or return value for 'GtkClosureExpression'`, checked in the floors venv at 3.46.0); `file_browser._closures()` tests for it and falls back to `Gtk.CustomSorter`. A test that patches `file_browser._closures` to return False sorts with the fallback and compares its orders with the C path's.

The timing probe: `STATE/scratch/chooserspeed/test_zz_dialog.py`, copied under `test/`, run sealed under `xvfb-run -d -s "-screen 0 1280x1024x24"` with `LOAD_N` (files), `ROUNDS`, and `LOAD_PROFILE=1` for cProfile on the third round. Files must be created in random order: tmpfs lists files in creation order, and files created in name order arrive nearly sorted (6074 comparisons for 3000 files, against 61,664 in random order), which hides the sort's cost.
