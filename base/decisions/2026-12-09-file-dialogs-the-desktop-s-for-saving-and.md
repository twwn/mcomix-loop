---
type: Ruling
title: "File dialogs: the desktop's for saving and folders, MComix's own browser for Open and Add books"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-09T09:48:31Z" }
replaces: [2026-12-08-the-file-browser-migration-is-a-campaign-done]
---

MComix's embedded Gtk.FileChooserWidget is replaced, as one campaign built anew from main. File > Open and the library's Add books use a file browser of MComix's own (mcomix/file_browser.py) with the preview column beside it. Its scope is what those two dialogs need: the folder's list, a path bar and a typed path, a read-only places pane (recent files, home, the desktop's standard folders, GTK bookmarks, mounted drives, the root or Windows drives), the file-type filters, a search, and the preview. It does not edit bookmarks, offer Other Locations or connecting to servers, or copy every feature of GTK's chooser. Every other file dialog (Save page as, the archive editor's Save As and Import, Move to > Other…, saving the WebP log, and the library's watch list and Relocate folder pickers) is the desktop's Gtk.FileDialog, which asks about overwriting and makes new folders itself; a note such as the editor's that archives are stored as ZIP moves out of the dialog into the window that opens it. The wip/file-browser branch is not merged, rebased or released: its commits are read only for hints. The campaign removes the Gtk.FileChooser deprecation warnings once nothing uses the chooser.
