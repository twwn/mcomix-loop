---
type: Ruling
title: Compiled catalogues (.mo) are not committed
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-12-12T19:19:04Z" }
---

The repository carries the translation catalogues as mcomix/messages/<lang>/LC_MESSAGES/mcomix.po and the template mcomix.pot only; no compiled mcomix.mo is committed. The .mo files are compiled from the .po when MComix is built (the wheel, the source archive's build, the Windows packages, the Flatpak), and a checkout run without a build reads the .po directly. Reason: a .mo's offset tables change wholesale with every string, so committing them made the compiled catalogues the largest part of the repository's history.
