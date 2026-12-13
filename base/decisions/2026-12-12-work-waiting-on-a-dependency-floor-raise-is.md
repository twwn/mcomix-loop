---
type: Ruling
title: Work waiting on a dependency floor raise is indexed
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-12-12T23:42:32Z" }
---

Every change that would need a higher floor of a dependency (Python, GTK, PyGObject, pycairo, Pillow, GLib or another library docs/install.md names) is recorded, whatever the user decides about raising that floor: in the 'Dependency floors' section of docs/development.md, one entry per change, naming the floor it needs, what it would gain (measured where it is a speed-up), and the code it touches, and in a comment at that code naming the floor, so that once a floor is raised every change it unlocks can be found and worked through in turn. The same section says why each floor is at its version. Where a version check can give users of a newer library the change while keeping the floor, that is preferred to waiting.
