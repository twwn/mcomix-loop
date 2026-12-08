---
type: Iteration Notes
---
## Gate numbers as of 716e18fe (seed from another installation; re-baseline)

    716e18fe        5873 passed, 3 skipped, 12 xfailed; flake8 silent; mypy OK in 188 files; floors and slow (test_webp_books) 66 passed; Wine: test_webp_books + test_shrink_dialog 87 passed, 7 skipped
    space-saving    STATE/scratch/shrinkbench (mk.py makes the books, bench.py MODE SRC WORK; AT_ONCE, PRE, KIND, ROOT env): survey of 8 books x24 JPEG 3000x5200 1.88 s at 08094473 (17.43 s before); shrink 8 books 16.46/12.17 s one/two at once (13.17 s at 6382944c, 16.9 of 24 logical CPUs busy); lossless 8 PNG books 59.71 s with 22.2 of 24 busy; repack of 8 stored PNG books 0.61 s at c1396210; repack 8 books x24 JPEG 1/2/4/8 at once (STATE/scratch/repackbench, bench.py with KIND=7z|rar|zipdefl): 7z 11.37/5.53/3.01/1.66 s, RAR 10.29/5.14/2.88/1.98 s
    duplicates      find() at 00aa913f: smooth set (STATE/probes/dup_find_profile.py time) 0.89 s, drawn set (STATE/scratch/dup_drawn_time.py) 1.10 s (26.12: 0.66 and 0.69 s). Recall (STATE/scratch/dupprobe): cut covers 33/160 missed, mirror+cut 23, jpeg40 0, half 0, grey+jpeg 1; 3-page cut books 2/80, 6-page 0/80.
    floors venv     whole suite 4421 passed, 16 skipped, 20 xfailed at e62965cc (Pillow 10.1.0, PyGObject 3.46.0; STATE/scratch/floorsenv, CPython 3.12.14)
    catalogues      24, 950 translated each at 716e18fe; no "..." in any msgid or compiled message
    deprecations    15 names reached (at 840d5c6d)
    coverage        96% of 22357 statements, 814 missed (at e9303ee2)
    import time     mcomix.main 137.0 ms best of five (at 107f30d7)
    code scanning   no open alerts (2026-12-06, at 6382944c); Scorecard's analysis of 2026-12-03 (822c61b4) has no error
    CONFIG_FORMAT_VERSION 13 (since c23c32f2); DB_VERSION 15 (since 9bed2f80)
Quiet iterations: 0

## Campaign

None open.

## Questions for the user

None.

## What the last iteration changed

Nothing on this installation yet. These notes were seeded from another installation; the gate numbers above are that checkout's, and the leads below were true there. Re-baseline the gates on a clean tree, then rewrite this file as your own.

## Leads worth picking up

- Lead 47 (first): find() on pages mostly white is slow: test_library_duplicates.py test_a_copy_among_many_pages_mostly_white takes 8.86 s here alone (-p no:xdist --durations) and 47.85 s on Windows (run 47645521518), the slowest test. cProfile (wrapper module in test/ calling the test): 15.9 s, all in _join_similar: 46,293 _same_page, 8,344 _moved_difference, 427,582 apart() whose Python sum over 256 floats takes ~4.6 s; _cut+_evened ~5.8 s. A memo across pairs barely helps (rejected.md). Ideas: do apart() in C through Pillow (evened 'F' images, |a-b| and the mean by resize((1,1), BOX)) - ImageMath.lambda_eval needs Pillow 10.3, the floor is 10.1, and float32 may move borderline pairs, so check dupprobe recall and both benches; or a cheap lower bound that skips the descent. Baselines at 716e18fe: dup_find_profile.py time best 0.955 s, dup_drawn_time.py 1.184 s.
- Lead 46 (low): Repack drops RAR/7z/tar empty folders and RAR archive comments (handlers list no folders; ruling 2026-12-06 keeps ZIP only). Only if the user asks.
- Lead 46b: the repack's per-book room check (archive_packer.check_room_for) does not count the other books written at once into the books' disk; a full disk is caught (webp_dialog._disk_full) but later. Measure before changing.
- Lead 44e: run the two new tests of 8e8ffb05 under Wine (STATE/probes/wine_pytest.sh on an export; technique "The test suite under Wine"): they rename a book between folders, which Windows refuses while its cover is read (_held waits for the covers). Then the follow across folders at scale: 1,500 books moved among 16,500 cost 1,500 _book_path_changed walks (lead 44c), about 9 s.
- Lead 44c: book_area.py `_book_path_changed` walks every cover (`_each_item()`) per moved book: 4.8 ms at 8,000 covers, ~9 s for 1,500 moved. An index of covers by path must survive set_items/set_sort_order/append_item; check hits with store.find. Probe: a test module building `_BookArea(_RenamingLibrary())` as test_book_area.py does; close the area before the backend.
- Lead 42b (low): coarse hash misses 33/160 cut covers (STATE/scratch/dupprobe/test_zz_duprecall.py); technique "The duplicate search, timed". Only an idea costing < 1/10 of find().
- Lead 41: fruitless looks since 98368348: 0 (kinds tried: rejected.md, 6382944c and fb14ff20 lines). Next: a look of a new kind, or the due sweep lenses.
- After every loop commit: `git bundle create /home/<user>/.claude/skills/mcomix-loop/state/scratch/unpushed.bundle origin/main..main` (the checkout is on tmpfs).
- Lead 01s: test_edit_dialog.py test_a_page_is_saved_from_the_page_menu flaky under -n 8 ("left on screen: MessageDialog").
- Commits fcc0c8e1 to f27d9264 hold tests that write the user's real bookmarks: never run those commits' tests except through sealed.sh.
- GTK prompts for upstream: STATE/scratch/gtk-prompts/README.md (keep).
- Lead 01p: after Monday's flatpak-updates run, `gh run list --repo twwn/mcomix --workflow flatpak-updates.yml --limit 2`.
- Lead 01n: verify 0f597560 on the first x86_64 Flatpak run on an AWS runner: no "Invalid cross-device link".
- Lead 01o: worker segfault in test_file_chooser.py setUp under 3.15 (run 46554171568): rerun many times if it recurs.
- Lead 01h waits on question 21; the folders view on 41.
- Twins not reached: twins/formats.py enabled-action sets; book_area.py:2179 `_move_selected` unguarded by `manages` (unproven).
- Scheduled runs: fuzz.yml on push only. STATE/scratch/sf/changelog.md is current through 8e8ffb05.

## Prompt corrections

None.
