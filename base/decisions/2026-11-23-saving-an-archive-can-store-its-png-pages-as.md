---
type: Ruling
title: Saving an archive can store its PNG pages as lossless WebP
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-11-23T18:50:30Z" }
---

A preference, off by default, has MComix store each PNG page of an archive it writes (a book saved from the main window or the archive editor) as a lossless WebP instead. The pictures are encoded in parallel. A page becomes WebP only where the WebP is smaller and decodes to exactly the same pixels; any other page, and every page that is not a PNG, is written as it was. Lossy recompression on save (such as to AVIF) is not offered, because the save replaces the reader's archive in place.
