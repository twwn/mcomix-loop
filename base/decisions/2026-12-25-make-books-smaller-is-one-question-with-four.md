---
type: Ruling
title: "\"Make books smaller\" is one question with four ticks, in the library and in the main window"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-25T01:37:52Z" }
replaces: [2026-11-28-the-space-saving-commands-chain-through-ticks]
---

What makes books smaller is one command with one question (mcomix/smaller_dialog.py): "Make books smaller…" under "Free up space" in the covers' menu for the books selected, "Free up space…" in the File menu for the open book (key action make_smaller, no key by default; keys stored for the former store_webp, shrink_pages and repack_book reach it). It offers, in any combination, Make pages smaller without loss, Shrink oversized pages (with the height limit, WebP quality and least saving shown while it is ticked) and Repack as ZIP, and Also write books that have damaged files, leaving those files out. The ticks are those of the last time (preferences 'smaller without loss', 'smaller as zip', 'write without damaged files'), but for the shrink, which loses detail and is never ticked to begin with. With a shrink ticked the books are read and listed before anything is written; those left ticked are shrunk and get the other steps, the other books read get only the other steps, and the window counts them. The steps are one pass over each book, each page written once, the ZIP last. The preferences for saving an edited archive do not touch these ticks.
