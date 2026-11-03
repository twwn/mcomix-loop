---
type: Ruling
title: The folder walk stops at the shelf
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-10-03T11:55:03Z" }
---

Every key or action that leaves a book past its end walks on to the next book, passing over folders that hold no book. The walk is bounded by the shelf, the parent of the folder of the book opened by hand: it goes depth-first in natural order through the shelf's subfolders down to two levels below it, never climbs above the shelf, never descends through a symlinked folder, and runs the same way in both directions.
