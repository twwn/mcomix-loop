---
type: Ruling
title: The file-browser migration is a campaign done anew on main
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-12-08T21:58:37Z" }
replaces: [2026-09-14-wip-file-browser-stays-out-of-the-release]
---

MComix's embedded Gtk.FileChooser is replaced by a file browser of its own, as a campaign built anew from main. The wip/file-browser branch is not merged, rebased or released: its commits are read only for hints on design, traps and tests. The campaign removes the Gtk.FileChooser deprecation warnings once nothing uses the chooser.
