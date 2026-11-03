---
type: Ruling
title: An unset FLATPAK_UPDATES_TOKEN is not a failure
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-11-02T20:27:15Z" }
---

While FLATPAK_UPDATES_TOKEN is unset, newer releases of the Flatpak's modules do not fail flatpak-updates.yml: the run succeeds and names them in its summary and in a notice.
