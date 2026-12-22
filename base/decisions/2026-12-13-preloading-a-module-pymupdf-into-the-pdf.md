---
type: Ruling
title: Preloading a module (PyMuPDF into the PDF forkserver)
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-13T20:35:50Z" }
---

A module may be preloaded into a helper process, such as PyMuPDF into the multiprocessing forkserver the PDF workers start from, only when nothing of it is loaded and no process is started before the first use it serves: memory may rise only once a PDF is opened or its cover made, and may then stay raised until MComix quits. MComix' own process never loads PyMuPDF.
