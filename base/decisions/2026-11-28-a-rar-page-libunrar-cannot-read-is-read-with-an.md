---
type: Ruling
title: A RAR page libunrar cannot read is read with an outside unrar or 7z
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-11-28T09:30:23Z" }
---

Where libunrar cannot read a member of a RAR archive (such as a page whose name contains '*'), MComix reads that member with the external unrar or 7z where one is installed, instead of leaving the page out; with neither installed, the page is left out as before.
