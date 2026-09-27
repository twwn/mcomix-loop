---
type: Ruling
title: No hard wrapping of Markdown prose
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-09-26T00:00:00Z" }
---

Markdown prose is not hard-wrapped: ChangeLog.md entries, release notes, docs/*.md and README keep each paragraph or list entry on one line (one sentence per line is fine), because GitHub release notes keep every line break and a wrapped section renders ragged. Commit messages keep the usual git wrapping.
