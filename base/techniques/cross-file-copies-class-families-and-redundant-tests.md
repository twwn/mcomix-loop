---
type: Technique
title: "Cross-file copies, class families and redundant tests: whole-tree censuses"
tags: [code]
sources:
  - { resource: "repo:test/test_copies.py" }
  - { resource: "repo:mcomix/dialog.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-13T10:59:33Z" }
---

# Cross-file copies, class families and redundant tests

Three censuses that list every case in the tree, for the main thread to triage, where an auditor capped at five leads samples. Each prints a list kept under `SCRATCH/clones/` as the baseline: the next run triages only what is new (diff the two). (corrected at 100342ab: sweep.sh runs clones.py and families.py for the `simpler` and `twins` lenses, as their `Census:` lines in sweep.md name, and keeps each lens's baseline in `SCRATCH/census/<lens>.keys`. It compares entries with their line numbers left out: two commits after the baseline, a plain diff called 14 of 124 groups at N=3 new, and none were.)

## clones.py: runs of statements alike across files

`STATE/probes/clones.py [N] [MIN_NODES] [root]`, pure ast, walks every subfolder (step_runs.py walks none, and compares statements as written). Local names, arguments and string and number constants are normalised away, attribute names kept, docstrings dropped; a run under MIN_NODES (25) AST nodes is left out. Groups print most copies first, `*` marking those spanning files. Run, sealed because it is a script under STATE: `/home/<user>/.claude/skills/mcomix-loop/scripts/sealed.sh env -u DISPLAY -u WAYLAND_DISPLAY timeout -k 5 60 python3 -I STATE/probes/clones.py 4 25 mcomix`.

At 3eb1a6ef: N=2/3/4 gave 134/128/62 groups, 51/53/31 spanning files. The longest spanning runs were the four worker windows' set-up (book check, duplicates, WebP, shrink), folded into `dialog.WorkDialog` (100342ab). The rest were idiom (rejected.md, the 100342ab line). What it cannot see: copies whose statements differ in order or in one call, and parallel classes whose methods are alike in purpose but not in text. families.py is for those.

## families.py: parallel classes

`STATE/probes/families.py [MIN_SHARED] [root]` lists pairs of classes in different files defining MIN_SHARED (4) or more methods of the same name, leaving out dunders, `do_*` and every name a base class under root already defines (overrides of one interface). At 100342ab: 10 pairs. The edit dialog's two areas share 9 (`_button_press _create_popup_menu _key_press _undo _redo get_file_listing snapshot restore _edit_dialog`). Others: bookmark_menu and recent (4), file_actions.FileActions and library book_area (5, the reader and library twins), book_area and collection_area (6). Each pair is a lead for both `simpler` (a shared base) and `twins` (where the two differ, a reader may meet the difference).

## Redundant tests: the per-test coverage map

Used for the test review at 6090 tests (it gave 5041, 344fd0e4..d9e28d1a). Files are in `SCRATCH/testreview/`. covrc is `[run] source=mcomix, dynamic_context=test_function, relative_files=True`. one.sh runs one test file serially, sealed, under xvfb, with `coverage run --rcfile covrc -p -m pytest`. Drive all of them with `ls test/test_*.py | xargs -P 8 -n 1 one.sh`; then run `coverage combine` and `coverage json --show-contexts` (683 MB). groups.py groups the tests of one class whose covered lines are identical: 258 groups, 365 extra tests. qualnames.py, a pytest plugin (`-p qualnames`, with PYTHONPATH set to its folder), writes items.tsv: each nodeid and the qualname that defines it. That counted the inherited runs: 1669, 1628 of them from ArchiveFormatTest's matrix. Identical coverage is a candidate, not a verdict: read both tests' assertions, since two tests through the same lines can ask different things. pytest-cov is not installed; coverage is.

## Hand mutants of GTK code, sliced

`SCRATCH/mut-dlg-run.py` shows the shape. It holds a list of (file, old, new), each applied to an export (`git archive HEAD | tar -x`), runs that file's tests with `-x`, and restores the file in `finally`. Run it in slices that fit T_PYTEST (`python3 run.py <lo> <hi>`). Two traps:
- A slice killed by the outer timeout skips the `finally`, and the next slice runs on a tree still mutated (shown as "NOT UNIQUE 0"). Check with `diff -r -q -x __pycache__ mcomix <export>/mcomix` after every slice.
- In zsh, `for r in "6 9"; do run.py $r` passes "6 9" as one argument; write `${=r}`.

A mutant that survives the file's tests may still die in the suite (WebP Stop died only by the whole of test_library_dialog), so run the whole test file before calling it a survivor.
- (at 860cfff3) **Test review 2** at 5098 tests (5082 passed; the user asked, the suite had not grown by a tenth). Files in `SCRATCH/testreview2/`; one.sh needs the full sealed prefix (`sealed.sh env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -d ... timeout -k 5 60`), and the per-file coverage runs in fifths so each Bash call stays under 170 s (each slice under 60 s). Per-function coverage contexts merge the generated ArchiveFormat classes, and per-nodeid contexts lost data on Python 3.14: measure each generated class in a coverage run of its own. Result: 246 identical-coverage groups, 343 extra tests, only 2 redundant on reading the assertions; 7 menu tests on one main window each merged; the suite left at 5071. The slowest tests are GTK set-up (MainWindowTest 365 tests, 31 CPU-s) and about 3 s of deliberate negative waits; nothing sleeps long.
