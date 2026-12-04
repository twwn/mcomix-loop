---
type: Ruling
title: The ChangeLog lists no fix of a feature new in the same release
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-11-30T17:50:21Z" }
---

A ChangeLog release section is written for readers of the release before it. A fix, or a speed-up, of a feature that is new in the same release gets no line of its own: what it fixed was never released. Its commit joins the feature's line, in the draft's comment, and the feature's line describes the feature as it ships. A fix of something the previous release already had gets a line, even if a commit since then changed it. Commits that change only tests, CI or how the code is laid out get no line. Sections come in this order: New, Library, Free up space, Editing and saving, Changes, Faster, Windows, Fixes. Within Fixes, lines are grouped by area: reading, archives, editing and saving, moving and deleting, library, dialogs. Each line is short and states one fact, in the style of 26.11.
