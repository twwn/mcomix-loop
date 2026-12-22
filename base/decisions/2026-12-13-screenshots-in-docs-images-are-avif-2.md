---
type: Ruling
title: Screenshots in docs/images are AVIF
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-12-13T10:50:12Z" }
replaces: [2026-12-13-screenshots-in-docs-images-are-avif]
---

Screenshots added to or regenerated in docs/images/ for the manual are AVIF files. Two kinds stay PNG: one the AppStream metainfo names (share/metainfo/mcomix.metainfo.xml, mcomix-mainwindow.png), because AppStream accepts only PNG and JPEG screenshots, and one README.md shows (mcomix-mainwindow.png, mcomix-covers.png), because README.md is also the package description PyPI renders, where PNG is what every viewer shows. A PNG kept for either reason is optimised with pngquant.
