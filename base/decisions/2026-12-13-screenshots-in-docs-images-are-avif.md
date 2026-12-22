---
type: Ruling
title: Screenshots in docs/images are AVIF
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-12-13T10:32:03Z" }
---

Screenshots added to or regenerated in docs/images/ for the manual are AVIF files. The one the AppStream metainfo names (share/metainfo/mcomix.metainfo.xml, mcomix-mainwindow.png) stays PNG, because AppStream accepts only PNG and JPEG screenshots; a page may show an AVIF copy of it. A PNG kept for that reason is still optimised with pngquant.
