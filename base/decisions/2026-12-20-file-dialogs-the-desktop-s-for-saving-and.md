---
type: Ruling
title: "File dialogs: the desktop's for saving and folders, MComix's own browser for Open and the library's Add"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T14:08:39Z" }
replaces: [2026-12-18-file-dialogs-the-desktop-s-for-saving-and]
---

File > Open and the library's Add… use a file browser of MComix's own (mcomix/file_browser.py), with the preview column beside it, in place of GTK's deprecated Gtk.FileChooserWidget. Its scope is what those two dialogs need: the folder's list, a path bar and a typed path, a places pane (recent files, home, the desktop's standard folders, GTK bookmarks, mounted drives, the root or Windows drives) in which GTK bookmarks can be added, renamed and removed as in GTK's own chooser, a folder dropped on it being bookmarked, the file-type filters, a search, and the preview. It does not offer Other Locations or connecting to servers, or copy every other feature of GTK's chooser. Every other file dialog (Save page as, the archive editor's Save As and Import, Move to > Other…, saving the WebP log, and the library's watch list and Relocate folder pickers) is the desktop's Gtk.FileDialog, which asks about overwriting and makes new folders itself; what MComix has to say about such a save, such as that the archive editor stores the book as a ZIP, goes in the dialog's title. The wip/file-browser branch is not merged, rebased or released.
