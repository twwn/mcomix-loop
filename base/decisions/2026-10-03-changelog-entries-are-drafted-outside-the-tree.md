---
type: Ruling
title: ChangeLog entries are drafted outside the tree until the release commit
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-10-03T11:38:27Z" }
---

ChangeLog.md changes only in the release commit. Until then the loop keeps the draft entries in its own changelog draft, outside the tree, current with every user-visible commit, and the release commit gathers them from there.
