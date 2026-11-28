---
type: Ruling
title: "fuzz.yml runs on push only, with no weekly schedule"
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-11-27T23:13:57Z" }
---

The fuzzing workflow, .github/workflows/fuzz.yml, has no schedule: it runs its short campaign on a push or pull request that changes a reader or a fuzz target, and the inputs under fuzz/regressions/ are replayed by test/test_fuzz_targets.py in every suite run. A new fuzz target is added where code that reads untrusted bytes has none, and a local mutation run is how a new target earns its place.
