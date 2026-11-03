---
type: Ruling
title: An rm guards every variable in its path
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-10-03T10:10:58Z" }
---

In shell code, an rm whose path is built from variables writes each as ${VAR:?}, such as rm "${U:?}/${d:?}", so that an empty one stops the command; otherwise the path is written literally.
