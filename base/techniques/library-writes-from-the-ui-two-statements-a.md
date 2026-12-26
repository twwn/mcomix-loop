---
type: Technique
title: "Library writes from the UI: two statements a book is seconds on disk"
tags: [code]
generated: { by: mcomix-loop/claude, at: "2026-12-22T02:39:32Z" }
---

- **Auto-commit costs about 4 ms a statement on this machine's xfs** (300 books x insert+delete: 2.414 s auto-commit, 0.015 s in one BEGIN IMMEDIATE ... COMMIT). /tmp is tmpfs, so a benchmark run under MComixTest's temporary home hides it: run the raw statements with `sqlite3.connect(<SCRATCH>/bench.db, isolation_level=None)`.
- **A test proves the transaction by tracing, not timing**: `backend._con.set_trace_callback(statements.append)` shows the sqlite3 module's own `BEGIN IMMEDIATE` and `COMMIT` once the connection's isolation level is set; under auto-commit it shows neither. Require one BEGIN before the first write and one COMMIT after the last (test_collection_area `test_books_moved_are_written_in_one_transaction`).
- Loops checked at 9a7bf625: add_progress_dialog, book_area's two removes, last_read_page's clear are wrapped; the drop handler now is; last_read_page's migration of the old lastread database is not, and runs once from an upgrade step.
- (added 2026-12-22) **Adding books, timed: `probes/bench_add_books.py`** (BOOKS, ROUNDS, PROFILE=1; FOLDER on a disk). Three traps it met: the main window opens the database, so the path is pointed at the disk in `prepare_main_window()`, before it (printed as `database`; check it); copies of one ZIP share one size, and `_book_of_same_file()` then compares each with all the others, which grew with the library and is not so for real books, so each copy gets a ZIP comment of its own length; and without an `os.sync()` the first commits wait for the copies to be written out. A commit is 11 ms on this xfs.
- (added 2026-12-22) **Work in slices on the main loop is a timer armed anew after each slice, at PRIORITY_DEFAULT_IDLE, never `idle_add`**: `FileHandler.close_file()` drains the loop while `context.pending()`, which an idle callback always is. A repeating `timeout_add` whose slice outlasts its interval is always due too. A test that calls the slice's method itself, with the first timer still armed, orphans that timer, and the dialog is alive in the next test of the same process (seen under Wine, where the files share one).
- (added 2026-12-22) **Threads against slices**: `sys.setswitchinterval(0.0005)` in a probe tells whether threads competing for the interpreter lock make the main thread slow (first 1000 books 2.5 s, 1.1 s with it).
