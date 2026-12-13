---
type: Ruling
title: "The file chooser remembers its settings in GTK's own FileChooser settings where installed"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-11T23:45:50Z" }
---

MComix's own file browser (File > Open, Library > Add books) keeps its view settings in GTK's shared schema org.gtk.gtk4.Settings.FileChooser through Gio.Settings wherever that schema is installed: show-hidden, sort-column, sort-order, sort-directories-first, show-size-column, show-type-column, date-format (with time), clock-format, sidebar-width and view-type (grid or list). Choices made in GTK's own chooser therefore carry over, and back. Where the schema is not installed (such as the Windows bundle), the same settings are MComix preferences. The preference 'show file chooser as grid' gives way to view-type. Tests run with GSETTINGS_BACKEND=memory so that no test writes the user's settings.
