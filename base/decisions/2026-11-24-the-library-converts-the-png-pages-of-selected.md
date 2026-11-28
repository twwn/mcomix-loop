---
type: Ruling
title: The library converts the PNG pages of selected books to lossless WebP
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-11-24T17:29:36Z" }
---

The library offers a command that stores the PNG pages of the selected books as lossless WebP, rewriting each archive in place by the same rules as a save with the 'png pages as webp when saving' preference on: a page becomes WebP only where the WebP is smaller and decodes to exactly the same pixels, every other page and file is written as it was, and the archive keeps its format where MComix can write it. Books with no PNG page, and books MComix cannot write back, are left untouched. The command shows its progress and can be cancelled; a cancelled book keeps its old archive.
