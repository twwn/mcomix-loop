---
type: Ruling
title: "A version keeps its leading zero, except in Python's own records"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-10-03T11:38:27Z" }
---

The tag and the release file names keep the version as `mcomix/constants.py` spells it, such as 26.09. Python's packaging metadata (the wheel, .dist-info, METADATA, PKG-INFO, PyPI) normalises it to 26.9, as PEP 440 requires, and no custom build backend respells it.
