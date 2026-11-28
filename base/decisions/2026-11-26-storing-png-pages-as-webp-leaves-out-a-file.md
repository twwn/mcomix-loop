---
type: Ruling
title: Storing PNG pages as WebP leaves out a file that cannot be read
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-11-26T14:23:42Z" }
---

When the command that stores a book's PNG pages as lossless WebP meets a file in the archive that cannot be read (a damaged member), it writes the book without that file instead of failing the whole book, and names the book and each file left out in its summary and in the log it can save. A book whose listing cannot be read, or whose unpacking fails for want of room or permission, is still not written.
