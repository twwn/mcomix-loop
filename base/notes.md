---
type: Iteration Notes
---
## Gate numbers as of 27a01833 (seed from another installation; re-baseline)

    27a01833         pytest 5676 passed, 14 skipped, 22 xfailed, 4708 subtests (49.8 s); floors and slow x3 pass; flake8 silent; mypy no issues in 194 files.
    under Wine       test_recent.py, MissingBooksByVolumeTest, NotWrittenBackTest, EditorFolderBookTest and RepackTest: 75 passed, 3 skipped, with all four fixes (2026-12-25). test_portability.py and test_library_backend.py at 66f4100c: 227 passed, 30 skipped; the two 7z books of EncryptedBookTest fail for want of 7z. test_no_name_runs_or_is_replaced_in_a_batch_file (e81e88a1) hangs on Wine's cmd and passed on Windows 11 and in the CI.
    many test files  a change of more than about four window-test files needs GATE_CHUNK=2 (or 1): eight in one slow run pass 60 s and read as HUNG.
    suite time       43-57 s against T_PYTEST 60 s on an idle machine; 59 s on a loaded one, where one run printed "pytest: HUNG". The limit stays (ruling 2026-12-16).
    floors           Ubuntu 24.04 (ruling 2026-12-13): Python 3.12, GTK 4.14, GLib 2.80, PyGObject 3.48.2, pycairo 1.25.1, Pillow 10.2.0, Adw 1.5. Venv STATE/scratch/floorsenv. Pillow 10.2 opens no La TIFF.
    catalogues       24, every msgid translated by the loop (ruling 2026-12-16); none reviewed by a native speaker. Worth a native look: fa, he, ko, lt, hu; P45d-P48 strings; one word for a folder in 20 catalogues (01b4acb6); P51e keyed status labels; he final mem in "Save page as"; the P53t/u letter moves; "View options" (a18b172a); "Bars", "Every book on show", the status bar copies, the fa underscore after ZWNJ; P55's "Rot_ate 90° counterclockwise" (the a stays).
    spelling         American English (ruling 2026-12-20-spelling-american-english.md). test_messages.BRITISH / british_forms() check the template, docs/**, README, the desktop file and the metainfo; exceptions BRITISH_EXCEPTIONS = {calibre}. Preference keys and identifiers keep their British spelling by the ruling.
    coverage         97% at d09894b5 (scratch/cov_i.txt); lines new since 9bc92877 read, two gaps got tests (0db5c7fa). view.py, edit_panel.py, file_actions.py, main.py: every missed line left after P63-P79 is triaged in REJECTED (guards and races). Deprecations: GdkPixbuf only. import mcomix.main 137.0 ms (at 107f30d7).
    code scanning    no open alerts (2026-12-25). CONFIG_FORMAT_VERSION 17; DB_VERSION 17.
    docs             16 pages; 13 images, 10 AVIF. mcomix-free-up-space.avif was taken at 5fa2bc04. Main window, continuous, library and editor pictures retaken at 8bf5dc4c (the library picture predates its bar, a18b172a); the other AVIFs predate the interface-review fixes.
    site             https://twwn.github.io/mcomix/ on just-the-docs v0.12.0, checked at e975aca1.
    CI               on 66f4100c (2026-12-25): Tests 51815976795, CodeQL, Manual and Pages green; Windows tests 51815976816 red with two failures, answered by b264fe02 and 27a01833. On 954a38b2 all green. On dc7a5566 all green, floors on attempt 2 (technique a-worker-that-aborts-inside-gtk.md). Fuzzing last ran on 81f35d4b, green. Release (test build) last ran on 62617dbe, green.
Quiet iterations: 0

## Campaign

None open.

## Questions for the user

None.

## What the last iteration changed

Nothing on this installation yet. These notes were seeded from another installation; the gate numbers above are that checkout's, and the leads below were true there. Re-baseline the gates on a clean tree, then rewrite this file as your own.

## Leads worth picking up

Under the ruling of 2026-12-22 only what the user, an issue or a discussion reports, security reports, red CI and breaking dependency changes may be worked. Workable now: what turns out red in the CI after the push. The others wait for their date, a report or the user.

- **Reported by the user on 2026-12-26, so workable now: the slideshow's own setting has no effect by default** (`mcomix/main.py`, `_open_neighbouring_book()`). Tried sealed at 27a01833, at the last page of the first of two ZIPs:
  - "Let the slideshow go on to the next book" off, "Open the next book past the last page" on (its default): the slideshow still opens the next book.
  - The other way round: the reader's own page turn opens the next book while a slideshow runs.
  - The user's decision of 2026-12-26: the first setting is for the slideshow's own turn only, the second for the reader's own page turn only, from an archive as from a folder of pictures. "Go on into the next folder" says how far both reach, and the keys too.
  - Read, not tried: with "Open the next book past the last page" off, a page turn still leaves a folder of pictures for the next folder.
  - Affected are the ruling of 2026-12-20 on moving from book to book across folders, the lines on these settings in docs/preferences.md and docs/reading.md, and `test_which_book_or_folder_comes_next_follows_the_two_preferences`.
00. After the push: Windows tests and Release (test build, both Flatpaks) on 27a01833.
0. After 2027-01-02: Dependabot's pull request for Pillow 13.1.0 in .github/requirements/tests.txt (alert 5 reads dismissed since 2026-12-24). The Flatpak manifest's Pillow follows by the Monday updates run. Flatpak updates runs its new image on Monday 2026-12-28. The first weekly Dependabot pull request should keep the markers in release.txt (`grep -c ' ; ' .github/requirements/release.txt` was not 0); if it drops them, the uv updater does not do what its source says.
1. Monday 2026-12-28: the Flatpak updates' pull request, if there are newer modules, should be a draft, and Ready for review should start CodeQL (9cc00f98).
2. Watch: ViewSearchTest::test_a_search_looks_among_every_book failed once (2026-12-21); the suite hung once at 100% (2026-12-20). The library list's width test is settled (d09894b5).
3. docs.yml:73 and fuzz.yml:92 have the apt pattern that broke floors (`sudo apt-get update &&` without list removal). Add the two lines if one fails.
4. Refactor/optimisation looks (ruling 2026-11-18): lint read at 9f701973, coverage at d09894b5. Fruitless looks in a row: 0 (692a4abb reset it).
5. Suspected, read in the code and not reproduced, none pressing: (a) book_store.py save(), the marks, turns and reading directions of a book: a failed write is only logged, while bookmarks, preferences and shortcuts now say so (message_dialog.tell_not_saved()); (b) view.py _follow_and_remove() follows moved books one at a time, and follow_book() may write the bookmarks file and the three book stores once per book that has something in them: time it with bookmarks on the books (state/probes/probe_bulk_library.py has none); (c) File > Save as a ZIP: whether the archive's own comment and the files' comments survive it, as they now do in "Free up space" (ad9e023a); (d) archive_base.py:758 `_write_output()`: when the page cannot be written (a full disk), the `finally` closes the pipe but never waits for the unpacker, which stays a zombie until the Popen object is collected (the only place in the program the warnings-as-errors trial of 2026-12-26 found, rejected.md:747); (e) archive_tools.py:441 `_VOLUME_NAME` and :519 read a RAR volume's number with `\d`, which also takes the digits of other scripts, and `int()` reads them, so `name.part١.rar` counts as volume 1; `[0-9]` would refuse it (read at 27a01833, not tried).
6. The covers' menu is still 15 items over one unread book; on a 600 px screen it scrolls when opened low. Further cuts would be judgment calls; not proposed.
8. The review of all rulings that ruling 2026-12-18 asks for once per release cycle was not done before 26.12.2 (nor before 26.12.1, as far as the records show).
- Sweeps due per state.sh: simpler docs windows twins amend. Not started: you said on 2026-12-22 "for now no new sweeps".
- Backlog: STATE/scratch/leads-backlog.md. Commits fcc0c8e1..f27d9264 (old history) hold tests that wrote the user's real bookmarks: never run them unsealed.


## Prompt corrections

None.
