---
type: Technique
title: "Find duplicates: measuring the page comparison against altered copies and distinct pages"
tags: [code]
sources:
  - { resource: "repo:mcomix/library/duplicates.py" }
  - { resource: "repo:mcomix/library/fingerprint.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-06T12:00:00Z" }
---
- **Altered copies**: `STATE/probes/dup_crop_probe.py` (run sealed under xvfb-run from the checkout, NORM=1 for evened levels) draws a cover on white and one edge to edge, alters it (JPEG, frame, crops of 2% to 8% each side or one side, scanner tags, 1 degree turn) and prints for each the plain difference, the coarse-hash parts kept (of 5; the search needs 3), and the least difference over side cuts; then the same over 79,800 pairs of distinct pages. At 2016e754: copies 13.2 or less moved, distinct pairs 23.8 or more; plain differences of copies 2.8 to 34.2.
- **No false match**: `STATE/probes/dup_distinct_pages.py` runs duplicates._same_page() over 300 distinct drawn pages at all 8 turns; it must print 0 same.
- **A scanner's tag moves the levels of the whole page**: picture_of() stretches levels to the darkest and lightest 1%, so a black tag over 1% of the page changes every pixel; compare with levels evened (mean and spread), not raw.
- **The 2,000-book speed set is pessimistic**: its smooth random pictures lie closer than real pages, so about 14% of its candidate pairs reach the moved comparison; drawn pages, 0.1%.
- **Cost of sampling**: `fingerprint.make()` grows linearly with the pages read (4 to 6 pages: +30% for big JPEG, +50% for PNG pages); find() grows faster than linearly in the samples per book (each candidate book pair compares each page with each).
