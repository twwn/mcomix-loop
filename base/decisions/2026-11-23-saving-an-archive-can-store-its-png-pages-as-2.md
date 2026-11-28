---
type: Ruling
title: Saving an archive can store its PNG pages as lossless WebP
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-11-23T18:51:25Z" }
replaces: [2026-11-23-saving-an-archive-can-store-its-png-pages-as]
---

A preference, off by default, has MComix store each PNG page of an archive it writes (a book saved from the main window or the archive editor) as a lossless WebP instead. The pictures are encoded in parallel. A page becomes WebP only where the WebP is smaller and decodes to exactly the same pixels; any other page, and every page that is not a PNG, is written as it was.
