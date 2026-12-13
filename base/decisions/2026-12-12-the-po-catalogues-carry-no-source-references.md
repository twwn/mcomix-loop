---
type: Ruling
title: The .po catalogues carry no source references and no obsolete entries
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-12-12T19:35:17Z" }
---

Each mcomix/messages/<lang>/LC_MESSAGES/mcomix.po is merged without #: source references (msgmerge --no-location) and without obsolete #~ entries (msgattrib --no-obsolete); mcomix/messages/mcomix.pot keeps its references, so where a msgid is used is looked up there. Reason: the references' line numbers change with every edit of the source and made most of the catalogues' history, and the obsolete entries are dead text the loop pays to read.
