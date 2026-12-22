---
type: Ruling
title: The suite timeout stays at 60 seconds
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-12-16T20:42:26Z" }
---

The pytest timeout T_PYTEST in state/config.sh stays at 60 seconds. The loop does not raise it, and does not change state/config.sh. A suite that comes near the limit is reported in the notes, not answered by raising the limit.
