---
type: Ruling
title: Program code before test-only work
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-12-05T14:23:45Z" }
---

When the loop picks its next piece of work, changes to the program code under mcomix/ (bugs, speed, structure, incomplete features, comments) come before work whose only change is to the tests, such as adding tests for mutants that survive or consolidating test helpers. Test-only work is taken up when no lead in the program code can be worked. A test that a program change needs, such as the regression test of a fix or the tests a refactor starts from, is part of that change and is not deprioritised.
