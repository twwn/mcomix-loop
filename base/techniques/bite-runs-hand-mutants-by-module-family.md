---
type: Technique
title: "Test bite: hand mutants by module family, and the runs so far"
tags: [testing]
sources:
  - { resource: "repo:pyproject.toml" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-13T03:20:00Z" }
---

# Test bite: hand mutants by module family, and the runs so far

How the `bite` lens of a sweep breaks code on purpose to find behaviour no test asks about, and the record of which module families it has covered. The lens takes a family not listed under "Runs so far", or else the one listed longest ago. After each run the main thread adds a line.

## How

- **Copy the tree.** An auditor's git has no `archive`, so in a sweep: `cp -a mcomix test pyproject.toml <probes>/tree/` from the worktree. In the main thread: `git archive HEAD | tar -x -C <SCRATCH dir>`. Never mutate the checkout or the worktree.
- **List the mutants** as JSON for `STATE/probes/mutants.py` (its docstring has the form). Make one change each, to what a reader meets: negate a condition or make it `False`, drop a call or a step (above all one after a Stop, a close or an error), change a value, or replace a handler with `lambda *a: None`. "old" must occur once in the file, so take enough of the line.
- **Run** a slice that fits the call: `<skill>/scripts/sealed.sh env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -d -s "-screen 0 1280x1024x24" timeout -k 5 160 python3 -I STATE/probes/mutants.py <tree> <mutants.json> <lo> <hi>`. Each test run gets PER_RUN seconds (50). A file left mutated by a killed slice is put back at the next start, where the runner finds its `.mutant-orig` (the trap "Hand mutants of GTK code, sliced" in [Cross-file copies, class families and redundant tests](cross-file-copies-class-families-and-redundant-tests.md) describes). Measured at 100342ab: one dialog.py mutant against test_book_check_dialog.py (7 tests) took about 3.5 s a run. Three mutants, start-up included, took 11.4 s.
- **A survivor of one test file may die in another.** WebP's Stop died only by the whole of test_library_dialog.py. Run every test file that imports the module (`git grep -l <module> test/`) before calling a mutant a survivor.
- **A survivor is a test lead** in the reader's terms ("Stop stays clickable after the work has stopped"). A mutant that changes nothing a reader or a caller can see is equivalent, and goes to `REJECTED`.
- **mutmut** suits modules whose tests run without GTK, in the main thread: [Refactor and optimisation looks](refactor-and-optimisation-looks-what-was-searched-and-how.md), its mutmut section. A kill through a GTK test proves nothing there. A survivor still counts.

## Runs so far

Oldest first: date, commit, family, mutants tried, survivors, outcome.

- 2026-11-23, de1c1c71 and 6b12929b (mutmut): book_store.py, 108 mutants, 6 survived. page_marks.py, page_rotations.py and reading_directions.py, 83 mutants, 7 survived. Of the 13 survivors, 7 were real gaps; the two commits added their tests.
- 2026-11-23, a2366ef2 and 8ff9123f (mutmut): tools.py, 462 mutants. With test_tools.py alone, 68 survived. With the callers' 16 test files, 21 survived.
- 2026-12-13, 3bafeceb (hand): the four worker windows (library/book_check_dialog.py, library/duplicates_dialog.py, webp_dialog.py, shrink_dialog.py), 19 mutants, 11 survived. 3bafeceb added their tests, then 100342ab moved the lifecycle into dialog.WorkDialog.
