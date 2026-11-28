---
type: Ruling
title: The library converts the PNG pages of selected books to lossless WebP
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-11-24T17:33:57Z" }
replaces: [2026-11-24-the-library-converts-the-png-pages-of-selected]
---

The library offers a command that stores the PNG pages of the selected books as lossless WebP, rewriting each archive in place. A page becomes WebP only where the WebP is smaller and decodes to exactly the same pixels. Otherwise the archive holds what it held, in the same format and under the same member names, a converted page changing only its extension from .png to .webp; bookmarks, marks, rotations and a chosen cover follow the renamed pages. Books with no PNG page, and books MComix cannot write back in their own format, are left untouched. The command shows its progress and can be cancelled; a cancelled book keeps its old archive.
