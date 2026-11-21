---
type: Ruling
title: The test suite runs on 8 workers; its memory is lowered by making tests hold less
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-11-21T09:49:02Z" }
---

WORKERS stays 8, though the suite peaks at about 7.1 GB on 8 workers. The loop does not propose lowering it again; it lowers the suite's memory by making the tests hold less.
