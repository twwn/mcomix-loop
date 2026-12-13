---
type: Ruling
title: "Dependency floors: the versions Ubuntu 24.04 LTS ships"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-13T00:03:30Z" }
---

MComix requires no newer library than the oldest supported Ubuntu LTS ships in its release pocket, and its floors are raised to exactly those versions: for Ubuntu 24.04 that is Python 3.12, GTK 4.14, GLib 2.80, PyGObject 3.48.2, pycairo 1.25.1 and Pillow 10.2.0, and libadwaita 1.5 where MComix uses it. Ubuntu 24.04 is the oldest of the current Debian stable, Ubuntu LTS and Fedora releases. RHEL, CentOS Stream, their rebuilds and openSUSE Leap 15 are not targets and hold no floor down. pyproject.toml, docs/install.md, the Dependency floors section of docs/development.md and the CI's floors job state the same versions. When the oldest supported Ubuntu LTS changes, the floors follow it, and the changes the table in docs/development.md lists for the new floors are made.
