---
type: Ruling
title: "File dialogs: the desktop's for saving and folders, MComix's own browser for Open and Add books"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-18T23:00:16Z" }
replaces: [2026-12-09-file-dialogs-the-desktop-s-for-saving-and]
---

File > Open and the library's Add books use a file browser of MComix's own (mcomix/file_browser.py), with the preview column beside it, in place of GTK's deprecated Gtk.FileChooserWidget. Its scope is what those two dialogs need: the folder's list, a path bar and a typed path, a read-only places pane (recent files, home, the desktop's standard folders, GTK bookmarks, mounted drives, the root or Windows drives), the file-type filters, a search, and the preview. It does not edit bookmarks, offer Other Locations or connecting to servers, or copy every feature of GTK's chooser. Every other file dialog (Save page as, the archive editor's Save As and Import, Move to > Other…, saving the WebP log, and the library's watch list and Relocate folder pickers) is the desktop's Gtk.FileDialog, which asks about overwriting and makes new folders itself; a note such as the editor's that archives are stored as ZIP sits in the window that opens the dialog, not in the dialog. The wip/file-browser branch is not merged, rebased or released.
