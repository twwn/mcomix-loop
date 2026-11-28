---
type: Technique
title: "The duplicate search, timed, and how its coarse hash was tuned"
tags: [code]
sources:
  - { resource: "repo:mcomix/library/duplicates.py" }
  - { resource: "repo:mcomix/library/fingerprint.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-11-28T02:30:00+01:00" }
---

- (at 3497c70d) STATE/probes/bench_duplicates.py N times duplicates.find() over N books of made-up pages, plus a slightly changed copy (levels +3, other file hashes) of every 50th one, so N + N/50 books in all. Each book has four smooth random pages: a 4x6 grid of random greys resized bicubic, then fingerprint.picture_of. It prints the books, the seconds, the groups and how many of the copies were found. Run it from the checkout under xvfb (it imports test for the MComixTest redirections). At 3497c70d: 20400 gives 20808 books, 6.83 s, 408 of 408 found; 5000 gives 1.6 s.
- (at 8d3c8882) **What made it fast.** At first each page was filed under 16-bit bands of a 64-bit median hash. Random pages share bands far more often than chance, so 1000 books took 36 s. Filing each page under every choice of 3 of its 5 12-bit parts (10 keys a page, and a page is compared only with those that share a key) brought 5100 books to 1.6 s. A cap that dropped crowded bands lost copies (74 of 100 found), so the pages many books share are judged by their true close matches instead (telling(), lazily), not by bucket sizes.
- (at 8d3c8882) STATE/scratch/hash81.py, if still there, compared hash schemes (mean 8x8, mean 16x16, gradients 8 and 16) and part widths on drawn pages and six kinds of copy (half size, JPEG 40, grey, WebP 60, a frame, a third the size at JPEG 20) against 450 unrelated pages. The copies kept 3 to 5 of the 5 parts of the 8x8 median hash. Rebuild it from this description before changing _PART_BITS or _PARTS_SHARED.
- (at 3497c70d) The measured distances (fingerprint.difference, mean absolute grey level of the 16x16 pictures) are: copies at most 4.9 apart, unrelated drawn pages at least 63, and NEAR is 12. test_library_fingerprint PictureTest holds a factor of two between them.
