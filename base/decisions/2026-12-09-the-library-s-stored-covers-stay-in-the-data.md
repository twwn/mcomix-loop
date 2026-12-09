---
type: Ruling
title: "The library's stored covers stay in the data folder"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-09T08:58:54Z" }
---

The library's stored covers, the folder library_covers (constants.LIBRARY_COVERS_PATH), stay in MComix's data folder (DATA_DIR), not in its cache folder. They cannot be rebuilt for books on unplugged drives or unmounted shares and are costly to rebuild for the others, so a cache cleaner must not remove them. The drawn-cover cache, library_covers_sized (constants.LIBRARY_COVERS_SIZED_PATH), stays in the cache folder, since it is rebuilt from the stored covers without reading any book.
