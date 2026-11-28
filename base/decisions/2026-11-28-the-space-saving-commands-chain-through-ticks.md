---
type: Ruling
title: The space-saving commands chain through ticks in their confirmations
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-11-28T16:17:24Z" }
---

The library's three commands that make books smaller (Make pages smaller without loss, Shrink oversized pages, Repack as ZIP) can be chained: each command's confirmation offers check buttons for the other two steps, ticked to begin with where the matching save preference is on ('png pages as webp when saving' for the lossless pages, 'save archive format' set to always a ZIP for the repack), and changeable for that run. Ticked steps run in the same pass over each book, each page written once: a page over the limit is shrunk to lossy WebP, any other page is made smaller without loss, and the container is written as a ZIP last. There is no fifth menu entry for the chain.
