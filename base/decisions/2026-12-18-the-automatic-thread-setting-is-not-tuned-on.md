---
type: Ruling
title: The automatic thread setting is not tuned on one machine
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-18T23:00:16Z" }
replaces: [2026-10-03-the-automatic-thread-setting-is-not-tuned-on]
---

Both thread preferences, 'max extract threads' for extraction and 'max threads' for thumbnails, default to 0, the automatic setting (tools.thread_count). It is never a number tuned on one machine: it is one thread for each processor the process may run on, and where each thread needs memory of its own, no more threads than fit in a sixteenth of the physical memory.
