---
type: Ruling
title: The lossless page conversions take GIF and JPEG pages as well as PNG
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-11-27T23:11:09Z" }
---

The lossless page conversions are not limited to PNG pages. Where MComix stores pages as lossless WebP (the library's command for selected books, the main window's entry for the open book, and the preference for archives it saves), a GIF page, still or animated, also becomes a lossless WebP where the WebP is smaller and decodes to exactly the same pixels, every frame shown for as long and the animation looping as often. A JPEG page is rewritten losslessly with jpegtran (-optimize, -copy all) where that is smaller, keeping its pixels and its metadata, and is never re-encoded. Every other rule of the PNG conversion applies to them alike: a converted page keeps its name but for the extension, the other files stay as they were, and what is kept by a page's name follows it. Where an earlier ruling names PNG pages only, this one widens it, and the commands' labels and the documentation name every kind of page they convert.
