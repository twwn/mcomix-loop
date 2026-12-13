---
type: Ruling
title: The .po catalogues carry no source references
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-12-12T19:38:38Z" }
replaces: [2026-12-12-the-po-catalogues-carry-no-source-references]
---

Each mcomix/messages/<lang>/LC_MESSAGES/mcomix.po is merged without #: source references (msgmerge --no-location); mcomix/messages/mcomix.pot keeps its references, so where a msgid is used is looked up there. The obsolete #~ entries stay in the catalogues: test/test_wiki.py reads them as the labels MComix has dropped, to find documentation of removed options. Reason: the references' line numbers change with every edit of the source and made most of the catalogues' history.
