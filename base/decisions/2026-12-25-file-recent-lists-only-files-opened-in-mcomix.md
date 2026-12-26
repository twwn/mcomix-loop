---
type: Ruling
title: "File > Recent lists only files opened in MComix"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-25T16:17:48Z" }
---

File > Recent lists only the local files MComix itself has opened, told by the application name GTK records with each entry of the desktop's recently used files (GLib.get_application_name(), which is the app id in the Flatpak). 'Clear list', and the offer to clear when 'Remember recently opened files' is turned off, remove those entries and leave what only other programs opened. A file both MComix and another program opened is one entry for GTK, and clearing removes it for both. The folders 'Move to' offers for files opened before come from the same entries. The file browser's Recent place still shows the whole desktop's list.
