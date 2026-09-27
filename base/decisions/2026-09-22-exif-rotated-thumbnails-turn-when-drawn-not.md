---
type: Ruling
title: "Exif-rotated thumbnails turn when drawn, not when stored"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-09-22T00:00:00Z" }
---

Thumbnails written to the shared freedesktop thumbnail cache, which other programs read, are stored with their Exif orientation applied. MComix draws each thumbnail turned the way its page is shown, so the thumbnails follow the `auto rotate from exif` preference. Library covers follow the Exif orientation too.
