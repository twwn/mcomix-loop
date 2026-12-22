---
type: Ruling
title: windows-tests.yml runs on the same pushes and pull requests as tests.yml
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-12-18T23:00:16Z" }
replaces: [2026-10-03-windows-tests-run-on-every-push]
---

windows-tests.yml runs on the same events as tests.yml: every push to main and every pull request, except those that change only the manual (docs/), Markdown files, artwork, and GitHub's issue, discussion, pull request and Dependabot files, which both workflows skip by the same paths-ignore list.
