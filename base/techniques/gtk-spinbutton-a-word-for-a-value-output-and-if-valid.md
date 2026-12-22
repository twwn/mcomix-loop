---
type: Technique
title: "GTK SpinButton: a word for a value (output signal, IF_VALID; the input signal is unusable from Python)"
tags: [gtk]
sources:
  - { resource: "repo:mcomix/preferences_dialog.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-20T23:18:18Z" }
---

# GTK SpinButton: a word for a value

To show a word such as "Auto" in place of 0 (or "All" for -1) in a `Gtk.SpinButton`, from PyGObject on GTK 4:

- **The 'output' signal works.** A handler `def output(spin) -> bool` that calls `spin.set_text(word)` and returns True when `spin.get_value()` is the value, and returns False otherwise, shows the word. GTK emits 'output' on a value change and on realize only. A spinner on a notebook tab not yet opened is not realized, so it keeps the number written when it was made: call the handler once yourself after connecting it. This is `_show_as_word` in preferences_dialog.py.
- **The 'input' signal does not work from Python.** It hands the handler a pointer to a double, as `new_value`. PyGObject passes the handler a float and cannot write the result back. Returning `(True, value)` printed "TypeError: can't convert return value to desired type" with "g_value_get_double: assertion 'G_VALUE_HOLDS_DOUBLE (value)' failed". Probed on GTK 4.24 and PyGObject 3.5x, 2026-12-20.
- **Without 'input', the default update policy turns the word into 0.** GTK's default input reads the text with `g_strtod`. A word fails to parse, and with `GTK_UPDATE_ALWAYS` the value becomes 0. That happens on focus-out, on `update()` and on Enter. "All" (-1) became 0 on a Tab past the field.
- **`set_update_policy(Gtk.SpinButtonUpdatePolicy.IF_VALID)` keeps the value instead.** A text that fails to parse, or a number out of range, leaves the value unchanged and has the text written out again. So the word survives focus-out, while typed numbers, the arrows and the keys still work. A typed number out of range is refused, not clamped.

Probe: a spin button at -1 beside an entry. Grab the spinner's focus, then the entry's, pump, and read `get_text()` and `get_value()`: with ALWAYS it prints '0' 0.0, with IF_VALID 'All' -1.0. `test_no_limit_is_shown_as_a_word_and_kept_past_the_focus` in test_preferences_dialog.py holds it. Without IF_VALID, its update step fails with "-1 != 0".
