---
type: Ruling
title: "Duplicated test code is consolidated in batches, and new tests use the shared helpers"
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-11-19T14:52:36Z" }
---

Duplicated test fixtures and helpers are consolidated in batches, several in one iteration, not one per iteration. New tests use the shared helpers documented under "Writing tests" in docs/development.md, and test/test_copies.py, which fails the suite on two near-identical function bodies, stays in it.
