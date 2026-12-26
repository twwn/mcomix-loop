---
type: Technique
title: Printing in a test, what runs between two sheets
tags: [gtk, testing]
sources:
  - { resource: "repo:mcomix/printing.py" }
  - { resource: "repo:test/test_printing.py" }
generated: { by: mcomix-loop/claude-opus-5-6, at: "2026-12-25T00:35:55Z" }
---

Gtk.PrintOperation with the EXPORT action writes a PDF without a dialog or a printer, and runs the main loop between two sheets: an idle handler opened another book there, and the sheets that followed came from it (fixed in 9d0eb23e).

- **To act between two sheets, connect to the operation's draw-page signal** and do it while the first sheet is drawn. An idle handler is no fixed point: closing a book runs the main loop itself, so the remaining sheets were printed before the test had deleted the files.
- **Count the pages loaded for print through a stand-in for the name in printing alone**: `Mock(wraps=image_tools, load_pixbuf=...)` patched as `printing.image_tools`. Patching `load_pixbuf` on the module itself also counts what the window's caching threads load.
- A print that is cancelled ends with Gtk.PrintOperationResult.CANCEL and no error, so what the user is told has to be kept by the caller.
