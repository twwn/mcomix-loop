---
type: Ruling
title: "The file browser keeps its settings in GTK's file chooser schema"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T14:08:40Z" }
replaces: [2026-12-11-the-file-chooser-remembers-its-settings-in-gtk]
---

MComix's own file browser (File > Open, the library's Add…) keeps its view settings in GTK's shared schema org.gtk.gtk4.Settings.FileChooser through Gio.Settings wherever that schema is installed: show-hidden, sort-column, sort-order, sort-directories-first, show-size-column, show-type-column, date-format (with time), clock-format, sidebar-width and view-type (grid or list). Choices made in GTK's own chooser therefore carry over, and back. Where the schema is not installed (such as the Windows bundle), the same settings are MComix preferences. The preference show file chooser as grid gives way to view-type. Tests run with GSETTINGS_BACKEND=memory so that no test writes the user's settings.
