---
type: Ruling
title: "Flatpak: the thumbnail store stays the sandbox's own"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-13T19:28:50Z" }
---

The Flatpak manifest (flatpak/io.github.twwn.mcomix.yml) grants no access to the host's thumbnail store (no --filesystem=xdg-cache/thumbnails). Inside the Flatpak, MComix stores and reads thumbnails in the thumbnails folder of the sandbox's own cache folder, which no other program shares. Reason: GIO, which the file browser and GTK use to find thumbnails, looks only in the sandbox's cache folder, so the permission alone would share nothing, and the sandbox stays narrower; on Flathub only Gwenview grants that permission.
