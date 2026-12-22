---
type: Technique
title: GTK: picking several rows in a test
tags: [testing, gtk]
sources:
  - { resource: "repo:mcomix/column_list.py" }
  - { resource: "repo:mcomix/widgets.py" }
  - { resource: "repo:mcomix/edit_comment_area.py" }
generated: { by: mcomix-loop/claude-haiku-5-5, at: "2026-12-16T16:24:25Z" }
---

# GTK: picking several rows in a test

A `ColumnListView(multiple=True)` shows a `Gtk.MultiSelection`. Its `select_item(position, False)` adds the position to the selection; `True`, which `select_only()` passes, replaces the selection. So a test that picks two rows does `area._list.select_only(0)`, then `area._list.selection.select_item(1, False)`.

On a single-selection view the same second call replaces the first row, so a test that expects two picked out fails there. That failure is the bite check for a change to a view's selection mode (edit_comment_area.py:39, commit 33f77783).

Both views start with nothing picked out: column_list.py turns autoselect off for the single case, as a TreeView did, so a test does not need to clear a first selection.

`get_selected_rows()` returns the rows in display order as a new list, so removing rows while looping over it is safe (edit_comment_area.py `_remove_file`).
