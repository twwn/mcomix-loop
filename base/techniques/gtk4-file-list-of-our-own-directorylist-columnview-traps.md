---
type: Technique
title: "A GTK4 file list of our own: DirectoryList, ColumnView and their traps"
tags: [gtk]
sources:
  - { resource: "repo:mcomix/file_browser.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-09T10:20:00Z" }
---

# A GTK4 file list of our own: DirectoryList, ColumnView and their traps

What the abandoned branch wip/file-browser (last 2026-09-05; its mcomix/file_browser.py and test/test_file_browser.py) learned while replacing Gtk.FileChooserWidget, read at 97e1ba85 for the file-browser campaign. Read with `git show wip/file-browser:mcomix/file_browser.py`; line numbers below are that file's.

## The model chain that worked

Gtk.DirectoryList (monitored, with an explicit attribute string) -> Gtk.FilterListModel (one Gtk.CustomFilter: hidden files, search text, then `Gtk.FileFilter.match` on the Gio.FileInfo) -> Gtk.SortListModel (Gtk.MultiSorter: a folders-first CustomSorter, then the ColumnView's own sorter) -> Gtk.SingleSelection, swapped for Gtk.MultiSelection on set_select_multiple -> Gtk.ColumnView with SignalListItemFactory columns Name, Size, Modified. No threads: the directory list loads asynchronously; wait on `notify::loading` (`is_loading()` false) before reading it or selecting in it.

## Traps

- A ColumnView sorts nothing until a header is clicked: call `sort_by_column` once at start (l.477).
- A natural-order name key built in each comparison is slow: cache it per name (l.519).
- Handing a Gtk.DropDown a new model resets it to item 0, which reads as the user picking that filter: keep one persistent Gtk.StringList and guard the handler while changing it (l.232-239, 1025-1035). Removing a filter: take it out of the filter list before the name list, since the selection moves and the handler reads the list by position (l.1002).
- Gtk.SearchEntry delays `search-changed`: reset the search text by hand when the folder changes (l.732).
- `Gtk.Entry.grab_focus()` selects all of it (see the technique on that); put the caret back with `set_position(-1)` (l.1093).
- A Gtk.Popover whose parent has no toplevel crashes when realized: check `get_root()` first (l.875, 1178, 1369).
- Escape in a typed-path entry is handled by a key controller on the entry, not a shortcut, since the dialog closes on Escape too.
- Selecting a file named before its folder has loaded has to wait for the load; scroll_to needs an idle callback until the rows exist (l.772-780).
- A ColumnView gives no row at a coordinate: each cell remembers the FileInfo it shows, and a right-click walks the cells (l.1384-1408). A row scrolled out of view has no widget.
- An enumerator's Gio.FileInfo lacks `standard::file`; DirectoryList's has it. Set it with `set_attribute_object` for infos from `enumerate_children_async` (l.676-684).
- A gvfs mount's `get_root().get_path()` may be None (l.1540).
- `Gtk.FileFilter` has no add_custom in GTK4: keep the rules (mime types, patterns) beside the filter so code that matches paths outside the list, like a recursive folder walk, can apply them.
- A preview Gtk.Picture needs `content-fit` SCALE_DOWN or it blurs; preview labels need fixed `width_chars` or the list shifts as they change.
- An overwrite question asked from the `response` handler comes too late to veto it: finish the accept in the question's callback.

## Tests worth having (the branch's, to re-derive)

Its helper placed the browser in a real Gtk.Window, set the folder, waited for `is_loading()` false, then pumped. It held: natural order; folders first; a filter never hides a folder; hidden files out until asked; going up selects the folder just left; root has nothing above; one path button per folder; a named file selected once loaded; single selection until multiple is asked; selection-changed fires; save answers with the typed name, stem selected; changing the filter list keeps the filter in use; arrow keys between search box and list; typed path selects and activates, unknown path kept and marked, Escape; the place in use marked; right-click selection rules; Tab completion, hidden names, tilde; recursive search depth stop and cancel on leaving; new-folder refusals keep the name and show why.

## How GTK's and Files' searches work (read 2026-12-09)

GTK 4.24's chooser on this machine has two search engines only: GtkSearchEngineTracker3 (the localsearch index, through libtinysparql) and GtkSearchEngineModel (the folder already loaded); `strings /usr/lib/libgtk-4.so.1 | grep GtkSearchEngine` lists them. GTK dropped its own recursive walk (gtk issue 2392), so without the index (Windows, or no localsearch) its search finds only what the shown folder holds. Files (Nautilus) keeps a walk of its own, the "simple" engine, beside localsearch, the model and recent files. A browser of MComix's own gets recursion only from a walk of its own or a localsearch query.

## The chooser on main (read at 97e1ba85)

one Gtk.FileChooserWidget in _BaseFileChooserDialog (file_chooser_base_dialog.py:266, preview polled every 200 ms); subclasses Main (Open, ui.py:641), Library (Add books, book_area.py:371, collection_area.py:136), Simple (Save page as file_actions.py:1359, editor Save As/Import edit_dialog.py:471/493, Move to Other… move_menu.py:194 SELECT_FOLDER, WebP log webp_dialog.py:674). widgets.py:172-199 chooser helpers; theme.py:158 CSS; prefs preferences.py:139-144. Gtk.FileDialog select_folder at watchlist.py:203, relocate_dialog.py:116 (not deprecated; desktop's colours). Tests: test_file_chooser.py (66), test_dialog_freed.py:192-224, test/__init__.py:714, test_harness.py:60.

## Names that are not UTF-8 (added at cf188e95+1)

A Linux name that is not UTF-8 comes from Gio (`get_path()`, `get_basename()`) and from `os` with surrogate escapes (`'caf\udce9'`). Every GTK string setter (`Gtk.Label.set_text`, `tooltip_text`, `Gtk.Entry.set_text`, `Gdk.ContentProvider.new_for_value`) and a GObject signal declared with a `str` parameter raise `UnicodeEncodeError` on it. Show it through `i18n.to_display_string()` (U+FFFD for each undecodable byte; `labels.FormattedLabel.set_text` already does), keep the path itself for the file system, and declare a signal that carries a path with `object`. Gio's own `standard::display-name` adds " (invalid encoding)" (translated) to such a name.

A test that makes such a name: skip it on win32 (a Windows name is UTF-16), make the files with `os.fsdecode(b'caf\xe9')`, and keep the path out of everything the test captures: under xdist a captured log or stdout line holding a surrogate (MComix logs the paths it loads at DEBUG) fails the whole run with `execnet.gateway_base.DumpError: strings must be utf-8 encodable` as an INTERNALERROR, while the same test passes without `-n`. A file chooser test that previewed such a file did this; the browser tests, which load nothing, do not.
