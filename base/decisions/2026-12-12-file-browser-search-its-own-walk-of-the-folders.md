---
type: Ruling
title: "File browser search: its own walk of the folders, no desktop file index"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-12T23:29:19Z" }
---

The file browser's search finds files by walking the folders below the current one itself. It does not ask a desktop file index (LocalSearch/TinySPARQL, Windows Search, Baloo), which would add an optional dependency, a Flatpak permission and a back end per platform for little gain over comic folders. This is revisited only if searches over large libraries are measured to be slow.
