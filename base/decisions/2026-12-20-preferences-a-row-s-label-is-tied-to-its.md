---
type: Ruling
title: "Preferences: a row's label is tied to its control; rows carry no access keys"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T22:45:50Z" }
---

In Preferences, the label at the left of a row is the mnemonic label of the control at its right (the first widget that is not a box, where the control is a box of them), so the control is named to a screen reader and a click on the label focuses it. The rows carry no access keys (no underscore in their labels): libadwaita's preference rows carry none by default, a tab holds up to forty rows whose letters would clash, and the keyboard reaches every row by Tab.
