---
type: Technique
title: "Space-saving commands: benchmarking Find Books, the shrink, lossless WebP and repack"
tags: [code]
sources:
  - { resource: "repo:mcomix/webp_books.py" }
  - { resource: "repo:mcomix/archive_packer.py" }
  - { resource: "repo:mcomix/webp_dialog.py" }
  - { resource: "repo:mcomix/smaller_dialog.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-25T01:41:17Z" }
---
- **The bench lives in STATE/scratch/shrinkbench** (rebuild it from this description if it is gone). `mk.py OUT BOOKS PAGES [jpg,png]` writes stored CBZs of synthetic drawn pages with noise: JPEG 3000x5200 (over the shrink's 4320 limit) and PNG 1800x2700. `src` holds 8 books of 24 pages, `src96` 4 JPEG books of 96. `bench.py MODE SRC WORK` copies `SRC/<kind>` to WORK and times `webp_books.survey` (survey), `convert(shrink=Shrink(4320, 90), trash=False)` (shrink), `convert()` of the PNG books (lossless) or `convert(repack=True)` (repack), wrapping `_unpack`, `check_zip`, `write_archive`, `shrink_instead` and `_over` to sum each phase. Environment: ROOT (the tree to import), AT_ONCE (books run at once, as the dialogs do), PRE (repack every book once first, for the "already packed" case), KIND. It prints wall and process CPU seconds and their ratio, the cores busy.
- **Run it sealed without a display**: `<skill>/scripts/sealed.sh env -u DISPLAY -u WAYLAND_DISPLAY ROOT=<checkout> AT_ONCE=2 timeout -k 5 170 python3 <bench>/bench.py shrink <bench>/src <bench>/work`. A `git archive` of an older commit under the bench folder, given as ROOT, is the before.
- **Read the cores-busy figure before tuning concurrency.** On the 24-thread i7-13700K (8 P-cores with two threads each, 8 E-cores) the lossless pass already keeps 22.2 busy at two books at once, so more books at once gain nothing; the shrink keeps about 17, the rest going to the unpack and write phases of the books at the ends. 16 logical threads busy are not 16 cores' worth: the P-cores' second threads add far less.
- **The PNG books mk.py writes are packed as a repack would pack them** (stored, PNG not worth deflating), so PRE=1 with KIND=png makes every book Skipped; measure the repack of PNG books without PRE.
