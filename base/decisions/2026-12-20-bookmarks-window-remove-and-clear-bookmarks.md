---
type: Ruling
title: "Bookmarks window: Remove and Clear bookmarks… start the button row, Close ends it"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T23:46:28Z" }
---

In the Edit bookmarks window (bookmark_dialog.py) the button row holds Remove and then Clear bookmarks… at its start, under the list's left edge, and Close alone at its end, with the row's free width between them; the row keeps 6 pixels off the window's edges, as the Note row above it does. The two list actions stay in the one bottom row rather than a toolbar row of their own under the list, so the list keeps its height. Reason: Remove stood beside Close, and a press that missed Close removed a bookmark without asking; Clear bookmarks… asks first, so it may stand beside Remove.
