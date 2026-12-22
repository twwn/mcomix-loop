---
type: Ruling
title: "Moving from book to book across folders, bounded by the folder above the book opened"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T14:08:39Z" }
replaces: [2026-12-18-moving-from-book-to-book-across-folders-bounded]
---

Next book and Previous book (Ctrl+Shift+N, Ctrl+Shift+P) at the last or first book of a folder, and a page turn past a book's end or start (Page Down, Page Up and the like), walk on to the neighbouring book when the preferences allow it. A page turn leaves an archive only with Open the next book past the last page (auto open next archive) on, and crosses into another folder only with auto open next directory on as well; Next book and Previous book need only auto open next directory. The walk crosses from folder to folder, passing over folders that hold no book, and is bounded by the parent of the folder of the book opened by hand: it goes depth-first in natural order through that parent's subfolders down to two levels below it, never climbs above it, never descends through a symlinked folder, and runs the same way in both directions. Entering a folder, it prefers the kind of book it leaves: from an archive, that folder's archives (its loose images only if it has no archives); from loose images, its images (its archives only if it has no images). A book opened from the library among the books on show walks those books instead; a book opened alone (from a file browser, the command line, or the library's Ctrl+Enter) walks from its own folder as above.
