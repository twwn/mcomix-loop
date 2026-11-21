---
type: Technique
title: "Crop borders: synthetic scans, and a random comparison with HEAD"
tags: [testing]
sources:
  - { resource: "repo:mcomix/image_tools.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-11-21T08:33:45Z" }
---

- **Two probes measure `border_box()`; both are test modules.** `STATE/probes/crop_probe.py` draws 18 pages of 1600 by 2400 with a known drawing box: clean, dark, a drawing in a corner, specks, a dark bed along one side or two, askew on a bed, a grey lid and the paper's edge line, yellowed paper, a spine shadow, noise, a page number, full bleed, a tone bleeding off the top, a gradient, a mostly blank page and a pale panel with no line round it. Its `Probe` test prints each page's box and the pixels of margin kept (positive) or drawing cut (negative) per side; its `Timing` test times HEAD's `border_box()` against the tree's on five page sizes. `STATE/probes/crop_fuzz.py` draws 300 random pages (seed 11) and tallies, for HEAD and the tree, pages that cut the drawing, pixels cut, margin kept, and pages left whole; `SAVE=<dir>` writes the pages where the tree cuts more. Copy under `test/`, run alone under the gate's `xvfb-run ... timeout -k 5 60 python3 -m pytest test/test_zz_crop_probe.py -q -s -p no:cacheprovider`, grep `PROBE`, remove the copy.
- **HEAD's copy of a module, for a before-and-after in one process:** `exec(compile(git show HEAD:mcomix/image_tools.py, ...), module.__dict__)` into a `types.ModuleType` whose `__file__` is the real module's. Its absolute imports resolve to the tree, which is fine for a pure function.
- **The drawn box of a random page is not the truth for faint lines.** A one-pixel line averages into the paper at a block of 6 pixels (within the tolerance of 40), and a frame drawn along the page's edge looks exactly like the paper's own edge. Both show up as "cut" in `crop_fuzz.py`; render the case (`SAVE`) before calling it a regression. At 446273f5 every page that cut more than HEAD was one of these.
- **The old corner-vote and bounding-box algorithm swung on one block.** Changing only how the blocks were averaged (gdk-pixbuf bilinear to Pillow `reduce()`) moved 135 of the 300 random boxes, some by 125 blocks, with the tallies unchanged. Compare tallies, not boxes, when the averaging changes.
- **What costs what (1600 by 2400, at 15dbc6a2):** `scale_simple(BILINEAR)` to blocks 5.7 ms; `pixbuf_to_pil()` of the whole page 2.4 ms (a copy through `get_pixels()`) plus `reduce()` 1.5 ms; `reduce()` over bands of 16 block rows through `new_subpixbuf()` 3.1 ms, faster than the whole page and copying at most one band. The walk adds 0.4 ms on a page with margins and 1.0 ms on a blank one, which it walks to the end.

## Run the fuzz on its own

crop_fuzz.py run after crop_probe.py in one pytest process draws different pages from the same seed (page md5s differ from case 11 on; border_box gives the same box where the page is the same), so its totals then read 31 / 6869 / 4394 instead of 32 / 6976 / 4375 at 446273f5. The totals quoted in notes and commit messages are from crop_fuzz.py run alone; compare like with like. Checked at 446273f5, 2026-11-21.
