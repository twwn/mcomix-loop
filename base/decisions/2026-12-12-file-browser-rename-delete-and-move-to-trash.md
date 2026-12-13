---
type: Ruling
title: "File browser: Rename, Delete and Move to Trash stay in the Open dialogs"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-12T13:17:01Z" }
---

The file browser of File → Open and the library's Add… keeps Rename, Delete and Move to Trash in its right-click menu, although GTK's own Open dialog offers them only when saving. Its comments and docs/reading.md do not claim GTK does the same. The confirmation of a permanent Delete makes Cancel the default button, as Dialog.add_confirmation_buttons() does for MComix' other confirmations, so Enter never deletes.
