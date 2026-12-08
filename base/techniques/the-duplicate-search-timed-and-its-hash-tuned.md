---
type: Technique
title: "The duplicate search, timed, and how its coarse hash was tuned"
tags: [code]
sources:
  - { resource: "repo:mcomix/library/duplicates.py" }
  - { resource: "repo:mcomix/library/fingerprint.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-06T13:30:00Z" }
---

- (at 3497c70d) STATE/probes/bench_duplicates.py N times duplicates.find() over N books of made-up pages, plus a slightly changed copy (levels +3, other file hashes) of every 50th one, so N + N/50 books in all. Each book has four smooth random pages: a 4x6 grid of random greys resized bicubic, then fingerprint.picture_of. It prints the books, the seconds, the groups and how many of the copies were found. Run it from the checkout under xvfb (it imports test for the MComixTest redirections). At 3497c70d: 20400 gives 20808 books, 6.83 s, 408 of 408 found; 5000 gives 1.6 s.
- (at 8d3c8882) **What made it fast.** At first each page was filed under 16-bit bands of a 64-bit median hash. Random pages share bands far more often than chance, so 1000 books took 36 s. Filing each page under every choice of 3 of its 5 12-bit parts (10 keys a page, and a page is compared only with those that share a key) brought 5100 books to 1.6 s. A cap that dropped crowded bands lost copies (74 of 100 found), so the pages many books share are judged by their true close matches instead (telling(), lazily), not by bucket sizes.
- (at 8d3c8882) STATE/scratch/hash81.py, if still there, compared hash schemes (mean 8x8, mean 16x16, gradients 8 and 16) and part widths on drawn pages and six kinds of copy (half size, JPEG 40, grey, WebP 60, a frame, a third the size at JPEG 20) against 450 unrelated pages. The copies kept 3 to 5 of the 5 parts of the 8x8 median hash. Rebuild it from this description before changing _PART_BITS or _PARTS_SHARED.
- (at 3497c70d) The measured distances (fingerprint.difference, mean absolute grey level of the 16x16 pictures) are: copies at most 4.9 apart, unrelated drawn pages at least 63, and NEAR is 12. test_library_fingerprint PictureTest holds a factor of two between them.

## Pairs found from one book only, and comparisons made twice (at 3837d03a)

- The coarse hash is not symmetric under a turn: page A turned t sharing 3 of 5 parts with B does not mean B turned back shares 3 with A, since the differing cells fall into other parts (and 4 cells lie in none). Probe: STATE/scratch/dupprobe/test_zz_dupprobe.py pattern - search() over {0: one, 1: two} and {0: two, 1: one}, compare bool(with_covers); before 3837d03a a mirrored cover cut 3/1/5/2 % differed in 17 of 160 seeds. Copy the probe into test/ (it imports test helpers), run sealed under xvfb, remove it.
- Keeping close/near both ways (under _TURNED_BACK) made find() slower (more _moved_difference: apart() 10,417 to 16,809 calls in the cProfile of probes/dup_find_profile.py) until same() memoised _same_page per unordered page pair; then 0.607-0.674 s against 0.665-0.705 s. Time against the parent by exporting it (git archive HEAD mcomix | tar -x -C SCRATCH/headtree) and running the probe with PYTHONPATH alternately; an MComix run of the user's on the machine adds +-0.05 s noise.
- A low-contrast page's 8x8 cells sit near their median: drawn_page(29) and its exact mirror differ by 1.3 as pictures yet 31 of 64 hash bits; 11 of 100 exact mirrors share fewer than 3 keys one way.

## Drawn pages, the median tie, and filing pages cut closer (at 8e256d3e)

- STATE/scratch/dup_drawn_time.py (rebuild if gone): 2,000 books of four drawn pages each (test.drawn_page's recipe at 150x225, 12 shapes, outline 1), pictures made once through fingerprint.picture_of of a PNG and pickled under SCRATCH, find() best of three. Run `sealed.sh env -u DISPLAY -u WAYLAND_DISPLAY PYTHONPATH=<tree> timeout -k 5 60 python3 <it>`. It exposes what the smooth random set of dup_find_profile.py cannot: pages with a white majority. At 98368348 it took 2.02 s (26.12: 0.79 s); 8e256d3e brought it to 0.73 s.
- The median threshold ties: a page with more than half its cells at the lightest level had an all-zero coarse hash, and all such pages shared every key (69 of 8,000 drawn pages made 23,460 of 23,777 colliding pairs). Count colliding pairs and the largest key bucket before blaming the comparisons.
- Filing each page also under its picture cut 1 and 2 _MOVE all round and 2 on each side alone (one Image.transform with a MESH of the six cuts, cells.translate for the threshold) raised per-page key recall from 699 to 1,035 of 1,200 altered copies, 3-page books cut 3/1/5/2 % missed 0 of 80 (32 before), at 2.6-2.8 times find()'s time on both sets (drawn 0.73 to 2.09 s, smooth 0.58 to 1.50 s). The diff is SCRATCH/lead42_filed_cuts.diff while it lasts. Cheaper variants measured worse: only four one-side cuts 1.30 s for 987; 4-of-5 keys for the cuts 1.22 s but recall fell below HEAD's; a two-page prefilter before comparing cost recall (8 of 80 short books missed) and saved little.
- test_a_library_of_books_alike_in_nothing_is_quick bounds find() over the smooth set at 5 s, and the Windows runner took 5.49 s when this machine took 0.645 s (98b623c7): a change that doubles find() here likely fails the Windows CI.

## Cut covers looked up, not filed (at 00aa913f)

- What landed: the first _COVER_PAGES pages with bits of each book are looked up (not filed) under the hashes of their picture cut each way of _LOOKED_UP_CUTS, in turns 0 and 1 (_CUT_TURNS); the six cut hashes are made once per cover by _cut_hashes(). A pair is kept both ways, so filing only the plain hash suffices. Numbers at 00aa913f: smooth 0.89 s, drawn 1.10 s (26.12: 0.66 and 0.69 s); recall probes (STATE/scratch/dupprobe, copy into test/, run sealed under xvfb, remove): cut 33/160, mirror+cut 23/160, jpeg40 0, half 0, grey+jpeg 1, 3-page cut books 2/80, 6-page 0/80.
- Variants measured on the way: cut hashes filed for covers only 1.41/1.01 s (drawn/smooth) for mirror+cut 25; looked up at turn 0 only 0.97/0.75 s but mirror+cut stayed at 83; computing the cut transform separately per turn cost 0.1 s more than sharing it.
- 25024a46 made keys by slicing the turned 64-byte hash into five 12-byte parts and joining three (one itemgetter per turn, bytes.translate for the threshold): 10 % off find(). Equivalence check: load the old and new duplicates.py side by side with importlib.util.spec_from_file_location and compare _page(sample).bits and keys(turn) over 20,000 pictures (noise, smooth, mostly white); the script was /tmp/claude-1000/s/821323322840/scratchpad/keys_same.py, rebuild from this.
- test_a_library_of_books_alike_in_nothing_is_quick's bound is 10 s since 09ce6166 (the Windows runner is about six times slower than this machine).
