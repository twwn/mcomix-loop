---
type: Ruling
title: "The Windows packages carry one MComix executable, without a console"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-09-26T00:00:00Z" }
---

The Windows packages ship one MComix executable, MComix.exe, built without a console. `MComix.exe -W debug -o mcomix.log` captures what a console would show, so no MComix.Console.exe is added back. Helper executables MComix runs, such as 7z.exe and JxrDecApp.exe, are not affected.
