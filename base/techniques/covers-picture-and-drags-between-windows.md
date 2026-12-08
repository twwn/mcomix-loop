---
type: Technique
title: The covers picture, and real drags between two MComix windows
tags: [gtk]
sources:
  - { resource: "repo:docs/images/mcomix-covers.png" }
  - { resource: "repo:mcomix/library/book_area.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-05T01:45:00Z" }
---

- **docs/images/mcomix-covers.png** (at f78fd192): `python3 -I STATE/probes/synth_covers.py <covers>` draws the 50 covers, then `SHELF_COVERS=<covers> python3 STATE/probes/screenshots.py <outdir> Probe.test_shelf` under `env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -d -s '-screen 0 2400x1700x24'` takes it; then `pngquant --speed 1`. Ten to a row, the fifth row cut off.
- **Covers grow with the screen**: their size is scaled by preview.screen_factor (screen height / 1080), so on a tall virtual screen they came out larger. The probe fixes the factor at 1.
- **A drag between two running MComix windows** (at f7429f63): STATE/probes/drag_books.sh with STATE/probes/test_zz_drag_books.py (copy the test into test/, remove it after). FROM=shelf or self with SX=80 SY=140, FROM=library or own with SX=200 SY=60, under `xvfb-run -d -s "-screen 0 1700x1200x24" drag_books.sh <outdir>`.
- **Gtk.Drag's get_surface() on X11 is a surface of its own for the drag, not the window the drag started in**: comparing it with the window's surface never matched, and a drop on its own window opened the book. Keep the drag from the source's drag-begin and compare that.
- **The guard reads the whole command**: a bare `python3 -c "import mcomix..."` in it, without xvfb-run before it, has the whole command refused.
- **A selected cover in the picture** (at 735c385d): `SHELF_SELECT=13` selects that position once the covers are drawn; the rest of the recipe is as above, all of it sealed (`sealed.sh env -u WAYLAND_DISPLAY GDK_BACKEND=x11 LANG=C.UTF-8 LANGUAGE=en xvfb-run ...`, PYTHONPATH=<REPO>). The synthetic covers of that picture are kept in STATE/scratch/selshots/covers.
- **The selection mark up close**: STATE/probes/selection_shots.py shows the main window's covers with SELECT (default 13) selected, one size of SIZES per process (the pixbuf cache keeps the first size across windows in one), in SCHEME (BLACK, LIGHT, DARK), with EXTRA_CSS laid over at VIEW_COLOUR_PRIORITY+1 for trying a rule; writes <outdir>/sel-<tag>-<size>.png, 2x around the selected cell, and prints the cell's and the picture's bounds. Under `-s '-screen 0 1400x1000x24'`.
- **At a scale of 2** (at f8f4e515): `GDK_SCALE=2` under Xvfb with a screen twice the size (`-s "-screen 0 2800x2000x24"`) gives the window scale factor 2; compute_bounds() answers logical pixels, so the probe multiplies its crop by window.get_scale_factor(). Under follow_theme() the probe runs with libadwaita (1.10 here) where it is installed, unlike the suite.
