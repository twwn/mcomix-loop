---
type: Ruling
title: "Spelling: American English"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T23:18:56Z" }
---

Every user-visible English string follows American spelling: every msgid in mcomix/messages/mcomix.pot (menus, dialogs, tooltips, the Shortcuts tab's titles, the About dialog), every page under docs/, README.md, share/metainfo/mcomix.metainfo.xml, share/applications/mcomix.desktop, and the ChangeLog.md section of the coming release (past releases' sections stay as written). That means -or not -our (color, behavior, favorite), -ize not -ise (recognize, organize), -er not -re (center), gray not grey, license as the noun, single consonants (canceled, labeled), and the American form of any other British spelling. Proper names and quoted GTK or GNOME labels stay as they are. Code identifiers, preference keys, config file keys, CSS class names and comments are not user-visible and stay as they are, even where a label and its preference key then differ (a key holding "colour" or "behaviour" stays, since users' stored files depend on it). A respelled msgid keeps each catalogue's existing translation; translators' text is not touched.
