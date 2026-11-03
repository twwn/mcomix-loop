---
type: Ruling
title: "A release request first checks the loop's notes"
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-11-01T11:49:10Z" }
---

When the user asks for a release, before the release commit the loop reads its notes (leads, questions, the CI line) and settles what touches the release: the CI runs the notes wait on, open code-scanning alerts, and the ChangeLog draft, brought up to date with every commit since the last release. It then reports what is done and what is left, blockers first.
