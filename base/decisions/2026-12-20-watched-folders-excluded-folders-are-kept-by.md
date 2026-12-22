---
type: Ruling
title: "Watched folders: excluded folders are kept by path, pass over everything under them, and leave their books in the library"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T21:07:25Z" }
---

The Watched folders dialog lists, under the heading "Excluded folders", folders the scan for new books and the folder watcher pass over, with everything under them. "Exclude…" opens a folder dialog that takes several folders at once and starts in the selected watched folder, or else the first; "Include", or Delete on that list, takes the selected folder off it. Any change makes closing the dialog scan and watch the folders again. Excluded folders are kept by path in the library database (table watchlist_exclusion), not by name or pattern: a folder picked in a dialog needs no syntax, and one name may be wanted in one series and not in another. A watched folder itself is always scanned, even where it lies inside an excluded folder, so a subfolder can be excluded from the folder above it and watched into a collection of its own. Books already added from a folder that is later excluded stay in the library. Relocate carries excluded folders under the old folder along, as it carries watched ones. Built-in names that are always passed over (NAS and system folders such as @eaDir or #recycle) are a separate question, not part of this rule.
