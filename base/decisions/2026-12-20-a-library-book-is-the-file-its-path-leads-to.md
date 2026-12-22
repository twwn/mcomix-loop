---
type: Ruling
title: "A library book is the file its path leads to, symbolic links resolved"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T14:20:26Z" }
replaces: [2026-12-05-a-library-book-is-the-file-its-path-leads-to]
---

The library holds one book per file. A path that leads, through symbolic links, to a file the library already holds under another path is not added again: adding it adds nothing and counts it as already in the library, and the path stored first stays. Stored paths are never rewritten to the file a link leads to: the path the reader added is the one shown, opened and walked from to the next book, including for a library kept in a linked folder. A book opened through any path that leads to a library book's file is that book, for its last page read and its place in Recent. Hard links, two names of one file on the same device, count as the same file, by device and inode. Books the library already holds twice through links stay until the reader runs Clean up, which offers to fold each such pair into the book stored first, joining their collections and keeping the later reading.
