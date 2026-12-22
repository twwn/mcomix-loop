---
type: Ruling
title: "Moving from book to book: across folders, bounded by the shelf"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-18T23:00:16Z" }
replaces: [2026-10-03-next-and-previous-archive-cross-into-the, 2026-10-03-page-down-up-across-folders-keeps-the-kind-of, 2026-10-03-the-folder-walk-stops-at-the-shelf]
---

With the preference 'auto open next directory' on (the default), every key or action that leaves a book past its end or its start walks on to the neighbouring book: a page turn past the end or the start (Page Down, Page Up and the like), and Next and Previous archive (Ctrl+Shift+N, Ctrl+Shift+P) at the last or first archive of a folder. The walk crosses from folder to folder, passing over folders that hold no book, and is bounded by the shelf, the parent of the folder of the book opened by hand: it goes depth-first in natural order through the shelf's subfolders down to two levels below it, never climbs above the shelf, never descends through a symlinked folder, and runs the same way in both directions. Entering a folder, it prefers the kind of book it leaves: from an archive, that folder's archives (its loose images only if it has no archives); from loose images, its images (its archives only if it has no images). A book opened from the library among the books on show walks those books instead; a book opened alone (from a file chooser, the command line, or the library's Ctrl+Enter) walks from its own folder as above.
