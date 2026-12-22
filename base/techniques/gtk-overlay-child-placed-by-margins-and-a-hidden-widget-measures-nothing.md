---
type: Technique
title: "GTK overlay: a child placed by its margins, get-child-position unusable from Python, a hidden widget measures nothing"
tags: [gtk]
sources:
  - { resource: "repo:mcomix/enhance_panel.py" }
  - { resource: "repo:mcomix/osd.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-19T23:38:29Z" }
---

# GTK overlay: placing a movable child, and measuring what is hidden

Found while making the Enhance image card draggable (01e36cef, GTK 4.24, PyGObject on Python 3.14).

- **`Gtk.Overlay`'s `get-child-position` cannot be answered from Python.** The handler is handed the caller-allocated `Gdk.Rectangle` as an argument; setting its fields and returning True placed a button at (67, 65), 46x20, not the (50, 60), 80x30 set. Returning `(True, rect)` is no better. Place an overlay child by `halign`/`valign` and its margins instead.
- **Margins wider than the overlay push the child off its start edge, quietly.** A child at `halign END` with `margin_end` 350 in a 400-wide overlay lay at x = -114, with no warning. So a child placed by margins is clamped by its owner, at every resize too: the page area emits `'resized'` (canvas.py) from idle after its size changes, which `EnhancePanel._place_card()` listens to while the card is shown.
- **A hidden widget measures 0x0.** `measure()` and `get_preferred_size()` on a widget with `visible` False answer nothing, so a size wanted while it is hidden (the Leave fullscreen button, hidden until the pointer moves) is taken before `set_visible(False)` and again whenever it is shown (`LeaveFullscreenButton.corner()`). Unrooted, a button still measures (48x48 for the osd circular button here).
- **Testing a placement**: `compute_point()`/`compute_bounds()` against the overlay read 0 or stale values until a frame has laid the child out; wait until the child's x plus its width plus its `margin_end` equals the overlay's width (test_enhance_panel.py `_bounds`). A GTK `Gtk.Frame` measures 2 px wider than its allocation (its CSS margin), so compare the panel, not the frame, with the overlay.
- **Driving a drag in a test**: find the `Gtk.GestureDrag` in `widget.observe_controllers()` and `emit('drag-begin', x, y)` then `emit('drag-update', dx, dy)`: the handlers run with the wiring tested too.
