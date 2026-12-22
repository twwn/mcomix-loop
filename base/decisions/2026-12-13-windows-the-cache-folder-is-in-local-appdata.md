---
type: Ruling
title: "Windows: the cache folder is in Local AppData, data and settings stay in Roaming"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-13T19:28:56Z" }
---

On Windows, what MComix keeps only to be quicker and can make again goes under the MComix folder of Local AppData (LOCALAPPDATA): the drawn-cover cache (library_covers_sized), the sweep's stamp and the thumbnail store (thumbnails, with its normal folder and the larger sizes beside it). The preferences and keys (the configuration folder) and the data folder (the library, its stored covers library_covers, bookmarks, last pages and the other data files) stay in the MComix folder of Roaming AppData (APPDATA). What older versions left of the cache in the Roaming folder (library_covers_sized and .thumbnails) is removed, not moved, since it can be made again. Reason: Microsoft's guidance keeps large or machine-specific files that can be rebuilt out of the roaming profile; the data stays where it is, as browsers and mail programs keep theirs, so no user data is moved.
