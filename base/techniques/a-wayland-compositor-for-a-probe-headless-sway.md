---
type: Technique
title: "A Wayland compositor for a probe: headless cage or sway, wtype, a pointer, grim"
tags: [gtk]
sources:
  - { resource: "repo:test/__init__.py" }
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-25T00:36:02Z" }
---

What shows only on Wayland (GTK's own key repeat, an input method, a synthesized motion, a dialog the compositor places) runs in a compositor of the probe's own, headless and sealed. The guard refuses `cage` and `sway` without `WLR_BACKENDS=headless`, without `sealed.sh` or without a timeout.

**Which one.** cage 0.3 shows one program full screen, needs no configuration file, prints the probe's output on its own and exits with the probe's status. It is the first choice for keys, a pointer or a screenshot. A window without a parent is as large as the output (a dialog over it keeps its own size), and cage does not offer what sway 1.12 does: text input and input methods (a private Fcitx), fractional scale, cursor shapes, clipboard managers, layer shell, activation. `wayland-info` in the probe's place (`cage -- wayland-info`) lists what a compositor offers, with versions. Those, and any question of how a window is sized or placed, go to sway, which the user runs (`XDG_CURRENT_DESKTOP=sway`).

## cage

    D=$(mktemp -d /tmp/wl.XXXXXX)
    XDG_RUNTIME_DIR=$D <skill>/scripts/sealed.sh env -u DISPLAY -u WAYLAND_DISPLAY -u SWAYSOCK \
        WLR_BACKENDS=headless WLR_RENDERER=pixman WLR_LIBINPUT_NO_DEVICES=1 \
        timeout -k 5 60 cage -- env -u DISPLAY GDK_BACKEND=wayland \
        python3 -m pytest -q -s -p no:cacheprovider test/test_zz_probe.py

- **The inner `env -u DISPLAY` is required, in cage and in sway:** with Xwayland on, the compositor sets DISPLAY, and test/__init__.py then pins GDK_BACKEND=x11 and drops WAYLAND_DISPLAY (to keep the suite off the reader's desktop), so the probe silently runs on X. Have the probe print `type(window.get_display()).__name__`.
- **XDG_RUNTIME_DIR is a short path, mode 700:** under a long one the Wayland socket's name is too long and the compositor exits at once.
- The output is 1280x720. cage's lines about Xwayland sockets, `/tmp/.X11-unix` and a DRM lease are harmless.

## sway

A configuration file with `xwayland disable`, `output HEADLESS-1 resolution 1920x1080` and `exec sh -c '<probe> > <log> 2>&1; swaymsg exit'`, started as `sway -c <file>` in the place of `cage -- ...` above. sway exports WAYLAND_DISPLAY and SWAYSOCK to what it execs, and its exit status says nothing about the probe: read the log.

- `swaymsg -t get_tree -r` gives each window's rect, a dialog as a `floating_con` with its `window_rect` (the size the client chose). At 273f3fe3 the trash-refused offer came out 389x145 floating, both buttons drawn, the same as under Xvfb; the probe was STATE/scratch/probe_edit_delete.py (edit, Apply, Save As, Delete), built on MainWindowTest and run as `Probe.test_flow` (the class name alone runs all 224 inherited tests).
- (at dd54a5a8) **Fractional scale:** `output HEADLESS-1 resolution 1920x1080 scale 1.5` gives GTK `get_scale_factor()` 2 while the library's covers record `device_scale` 1.5; scale 2 gives 2 and 2.0.
- (at dd54a5a8) GSK_RENDERER=ngl or vulkan fall back silently under WLR_RENDERER=pixman: print `type(window.get_renderer()).__name__`; under Xvfb ngl and vulkan do run (GLRenderer, VulkanRenderer on llvmpipe/lavapipe).

## Keys: wtype

- **A held key:** `wtype -s 300 -P Down -s 2000 -p Down`, started from the probe once its window is up. GTK makes the repeats itself on Wayland, from the repeat_info the compositor sends, so the key has to stay pressed. The `-s 300` comes first because a headless seat has no keyboard until wtype adds one: without it the press was lost under cage, though not under sway.
- **Names are X keysyms** (`Down`, `Next`, `Return`, `question`); a plain argument is typed as text, `'aé'` included; `-M ctrl` and `-m ctrl` press and release a modifier.
- **wtype brings a keymap of its own**, with a made-up key code for each key it types. So `-M ctrl -k question` arrives without Shift, which no keyboard sends (write `-M ctrl -M shift -k question`), and the code a handler is given is not the real key's. A question about layouts or key codes goes to xdotool under Xvfb after `setxkbmap`, or to STATE/probes/vkbd/vkbd.c, which presses one real evdev code on the default keymap: `vkbd 108 2000` (Down 108, Up 103, Next 109), built in a scratch folder with `wayland-scanner client-header virtual-keyboard-unstable-v1.xml vk.h; wayland-scanner private-code virtual-keyboard-unstable-v1.xml vk.c; gcc -o vkbd vkbd.c vk.c $(pkg-config --cflags --libs wayland-client xkbcommon)`.
- STATE/probes/probe_keyrepeat.py holds a key in the Open dialog and counts the rows the selection passes; copy it under test/ as test_zz_keyrepeat.py. At 9cc00f98 Down held two seconds took 38 steps from wtype and from vkbd, in cage (one vkbd run: 37) and in sway, and 39 under Xvfb, where xdotool holds the key and the server repeats.

## A pointer: vptr.py

- With `WLR_LIBINPUT_NO_DEVICES=1` there is no mouse, and `swaymsg seat - cursor set <x> <y>` moves a cursor no client sees: `WAYLAND_DEBUG=1` shows `wl_seat.capabilities(0)`, no wl_pointer, no enter, no motion. wtype has no pointer.
- `python3 STATE/probes/vptr.py X Y SECS [--click]` puts a virtual one at X,Y of the output through zwlr_virtual_pointer_manager_v1, which both compositors offer, holds it there unmoved for SECS and, with `--click`, presses the left button once. It is written on pywayland and generates the protocol's module from the .xml beside it at each start, so there is nothing to build. (It replaced vptr.c on 2026-12-22, which took every output for 1920x1080: asked for 640,360 in cage's 1280x720 it pointed at 427,240.) A fullscreened window lies at 0,0, so the point from `compute_point()` plus `get_surface_transform()` is the output's. Start it from the probe once the window is up, or before the probe (`python3 vptr.py 960 540 30 & sleep 1; ...`) and stop it by its process id.
- `--hold HELD` presses and keeps still for HELD seconds, and `--to X2 Y2` carries the button there before letting go: a real drag. STATE/probes/wayland_hold.py uses both on the archive editor's grid (copy it under test/ as test_zz_hold.py; it needs PROBES and OUT) and prints the cell's state flags, the focus and `is_active()` as they change, with a grim shot at each change. A shot can be one frame older than the flags printed beside it.
- **A window in a headless compositor is never active without a keyboard on the seat:** `is_active()` stayed False and the cells were drawn as in a background window until the probe started `wtype -s 40000 -k Shift_L`, which holds a virtual keyboard while it waits. Kill it by its process id at the end.
- STATE/probes/fullscreen_rest_flicker.py is what measured issue 73 (below) beside a running vptr.

## A screenshot

`grim <png>` from inside the probe takes the whole output, in either.

## An input method: a private Fcitx 5, in sway

(at 281f494f) Some bugs show only with the desktop's input method: a held arrow in the Open dialog's list moved once because the list took a Gtk.IMMulticontext, which on Wayland enables text-input-v3 and has sway route keys through the input method. STATE/probes/fcitx/inner.sh refuses the session's bus and a shell outside sway, starts `fcitx5 -d -r` with its folders under OUT, waits for it on the private bus, runs probe_keyrepeat.py and stops it:

    PROBES=STATE/probes OUT=<scratch folder> XDG_RUNTIME_DIR=$D <skill>/scripts/sealed.sh env -u DISPLAY -u WAYLAND_DISPLAY -u SWAYSOCK \
        WLR_BACKENDS=headless WLR_RENDERER=pixman WLR_LIBINPUT_NO_DEVICES=1 \
        timeout -k 5 60 dbus-run-session -- sway -c STATE/probes/fcitx/sway.cfg

The result is in `OUT/out.txt`: `grep -a '^PROBE'`, among many lines of GTK's about the missing accessibility bus. `PROBE_K` picks tests, `PROBE_NO_FCITX=1` is the control, and `PROBE_X11=1` with inner.sh started straight in xvfb-run and dbus-run-session is the X11 case (GTK_IM_MODULE=fcitx over D-Bus), where that bug did not show. Fcitx 5 loads its waylandim addon there and GTK picks its `wayland` IM module (not libim-fcitx5). wtype's keys pass through it. Never `pkill` fcitx5: the desktop runs its own.

## What a real pointer showed: issue 73

(at 9f2438dd) On the tree before 5900ff75 the pointer hid at 2.45 s and a motion at the same place reached the page area 0.04 s later, then again every 2 s, and the Leave fullscreen button was back at the end. sway sent no wl_pointer.motion: GTK made those up. With the button kept hidden (pointer_moved() returning at once) there was no motion and the pointer stayed hidden; with the pointer's hide disabled and the button left on, the motions came every 2 s. So the button going away, a change of what lies under the pointer, makes GTK synthesize the motion, and the cursor going away does not. Under Xvfb (X11) the same tree got no such motion, with the button or without it, in a real fullscreen or not. At 9f2438dd under sway: hidden at 2.07 s, no motion, the button gone. GTK hides the cursor properly: `wl_pointer.set_cursor(serial, surface)` and `attach(nil)` on that surface, a cursor with no content; a named cursor goes through `wp_cursor_shape_device_v1.set_shape`.

(at a1bfd054) The whole suite under headless cage: 13 failures, all assumptions of the tests. Twelve concern the size of a window, which cage makes as large as its output, and pass in floating sway; test_file_browser.py MenuTest::test_a_right_click_on_a_row_selects_it_beside_them_none takes a wrong spot for padding in both. Neither compositor takes the maximizing of a window back, so what a window returns to can be read (get_default_size()) but not seen.

- (added at 27a55799, 2026-12-25) **A crash at exit shows only in a whole process, on Wayland, by its status**: STATE/probes/exit106/try.sh <checkout> <close|quit> starts MComix under cage with a home of its own, focuses a cover, closes the window and prints the process's status (139 is SIGSEGV). It showed issue #106 before the fix (close 139, quit 0) and 0 after. No test in the suite can: it ends its process with os._exit().
