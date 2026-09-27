---
type: Ruling
title: "The loop reads the CI's results itself"
tags: [installation]
generated: { by: claude.ai/claude-opus-5.5, at: "2026-09-27T12:00:00Z" }
---

After a push, the loop reads the GitHub Actions runs and the release with read-only `gh` commands (the technique "The GitHub CI: reading its results, reproducing its jobs" has them) instead of waiting for the user to report them. Pushing, tagging and every other write to GitHub stay the user's, except the issue and project writes config.sh allows.
