---
type: Ruling
title: "The ChangeLog lists only what the previous release's users can notice"
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-11-30T17:55:02Z" }
replaces: [2026-11-30-the-changelog-lists-no-fix-of-a-feature-new-in]
---

A ChangeLog release section is written for readers of the release before it. A fix gets no line of its own when what it fixes never reached a release: a feature new in this same release, or a fault this same release brought in. The same holds for a speed-up of such a feature. Its commit joins the line of the feature or change it belongs to, in the draft's comment, and that line describes the feature as it ships. A fix of something the previous release already had gets a line, even if a commit since then changed it. Commits that change only tests, CI or how the code is laid out get no line. Sections come in this order: New, Library, Free up space, Editing and saving, Changes, Faster, Windows, Fixes. Within Fixes, lines are grouped by area: reading, archives, editing and saving, moving and deleting, library, dialogs. Each line is short and states one fact, in the style of 26.11.
