---
type: Technique
title: "Gtk.SearchEntry says search-changed again unprompted: a test sets the filter through the field"
tags: [gtk]
sources:
  - { resource: "repo:mcomix/library/view.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-19T22:59:35Z" }
---

A `Gtk.SearchEntry` (GTK 4.24 under Wine, MSYS2 UCRT64) emitted "search-changed" from the main loop with its text unchanged and no "changed" before it, some time after the view was built. Recorded by connecting "search-changed", "activate", "changed" and "notify::text" on the field in the test: only "search-changed" fired, the text '' (at 8f5cbcee, test/test_library_view.py CoversDrawnAgainTest).

The library view takes `filter_string` from the field on every "search-changed" (`LibraryView._search_changed`). A test that sets `view.filter_string = 'b-0'` directly has the stray signal put the empty field's None back, and every book shows. That was the CI's "False is not true : 10" in ShelfDrawnAgainTest, later CoversDrawnAgainTest, twice. Under Wine it failed seven runs in eight; on Linux the signal comes before the test's own step and nothing shows.

The rule: a test that sets what the view keeps from a widget sets the widget too (`view._search.set_text('b-0')` with the filter; `set_text('')` with the None), so a stray signal reads the same value back. In the app the filter only ever comes from the field, so the stray signal changes nothing there.

To find what changes such a value, record the stack where it is set: an instrumented copy in the Wine export (scratch/wine/tree is scratch, so edit it there and not in the tree) appending `traceback.format_stack()` to a module-level list, named in the test's failure message. Here the stack ended in `GLib.MainContext.iteration` inside the test's `wait_for`, with no Python caller: GTK's own signal.
