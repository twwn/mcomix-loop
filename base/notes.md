---
type: Iteration Notes
---
## Gate numbers as of 9cc00f98 (seed from another installation; re-baseline)

    9cc00f98        build: Flatpak updates' PR is a draft without the token; every pull_request workflow also runs on ready_for_review. pytest 5544 passed, 11 skipped, 22 xfailed, 4579 subtests (57.3 s, near T_PYTEST 60 s); flake8 silent; mypy no issues in 194 files; zizmor no findings.
    suite time       34-56 s against T_PYTEST 60 s on an idle machine; 59 s on a loaded one, where one run printed "pytest: HUNG". The limit stays (ruling 2026-12-16).
    floors           Ubuntu 24.04 (ruling 2026-12-13): Python 3.12, GTK 4.14, GLib 2.80, PyGObject 3.48.2, pycairo 1.25.1, Pillow 10.2.0, Adw 1.5. Venv STATE/scratch/floorsenv. Pillow 10.2 opens no La TIFF.
    catalogues       24, every msgid translated by the loop (ruling 2026-12-16); none reviewed by a native speaker. Worth a native look: fa, he, ko, lt, hu; P45d-P48 strings; "Folders"; P51e keyed status labels; he final mem in "Save page as"; the P53t/u letter moves; "View options" (a18b172a); "Bars", "Every book on show", the status bar copies, the fa underscore after ZWNJ; P55's "Rot_ate 90° counterclockwise" (the a stays).
    spelling         American English (ruling 2026-12-20-spelling-american-english.md). test_messages.BRITISH / british_forms() check the template, docs/**, README, the desktop file and the metainfo; exceptions BRITISH_EXCEPTIONS = {calibre}. Preference keys and identifiers keep their British spelling by the ruling.
    coverage         97% at 7feec8e7 (scratch/cov_7fee.txt). view.py, edit_panel.py, file_actions.py, main.py: every missed line left after P63-P79 is triaged in REJECTED (guards and races). Deprecations: GdkPixbuf only. import mcomix.main 137.0 ms (at 107f30d7).
    code scanning    no open alerts (2026-12-21 10:30). CONFIG_FORMAT_VERSION 17; DB_VERSION 16.
    docs             16 pages; 14 images, 10 AVIF. Main window, continuous, library and editor pictures retaken at 8bf5dc4c (the library picture predates its bar, a18b172a); the other AVIFs predate the interface-review fixes.
    site             https://twwn.github.io/mcomix/ on just-the-docs v0.12.0, checked at e975aca1.
    CI               on 8af0e668: CodeQL green; Tests red once (run 50780921650, the SIGUSR1 test, fixed by 882f18d0); Windows tests red (run 50780921672, CoverKeysTest KP_Enter/KP_Down, fixed by c1454050). On 2312eccc all green: Tests 50790078326, Windows tests 50790078478, CodeQL 50790078464; Monday's scheduled Tests, Release and Flatpak updates on 2312eccc green (2026-12-21). 26.12.1 pushed: Release 50825388188 and every push run on c488af79 green; Scorecard 50828848282 green. Every non-green run of the last 40 read; the older Windows reds are fixed by pushed commits (REJECTED line of 2026-12-21).
Quiet iterations: 0

## Campaign

None open.

## Questions for the user

None.

## What the last iteration changed

Nothing on this installation yet. These notes were seeded from another installation; the gate numbers above are that checkout's, and the leads below were true there. Re-baseline the gates on a clean tree, then rewrite this file as your own.

## Leads worth picking up

2. Watch: LibraryViewTest::test_the_list_keeps_the_width_it_was_given failed "260 != 150" (test_library_view.py:530) in slow run 3 of two gate runs at ~14:54 and ~15:00, then passed in 3 gate runs and 12 runs of its own on CPUs 4-5; setting the paned position when the list is shown again did not stop it (failed once with it, reverted); a diagnostic print in _sidebar_resized made it pass. Earlier watch: ViewSearchTest::test_a_search_looks_among_every_book failed once (2026-12-21); the suite hung once at 100% (2026-12-20). Suite time 57 s in one gate run against 60 s.
3. docs.yml:73 and fuzz.yml:92 have the apt pattern that broke floors (`sudo apt-get update &&` without list removal). Add the two lines if one fails.
4. Refactor/optimisation looks (ruling 2026-11-18): next the modules with fewer missed lines in cov_7fee.txt, or a fresh coverage run.
5. Nested main loops: postponed by you until after 26.12.1 (file_handler.py:891 close_file drains the main context; add_progress_dialog.py:135, archive_base.py:402).
6. The covers' menu is still 15 items over one unread book; on a 600 px screen it scrolls when opened low. Further cuts would be judgment calls (Open variants, Add/Move to collection); not proposed.
7. flatpak-updates.yml:87, `if git diff -U0 -- "$MANIFEST" | grep -q ...` under `shell: bash` (pipefail): grep leaves at the first match, and a git diff still writing then ends the pipeline with SIGPIPE's status, so the step would take an unrar beta for none (SC2337 of the installed shellcheck 0.12.0; read, not reproduced).
- Sweeps due per state.sh: simpler docs windows twins amend (not started, by your order of 2026-12-21).
- Backlog: STATE/scratch/leads-backlog.md. Commits fcc0c8e1..f27d9264 (old history) hold tests that wrote the user's real bookmarks: never run them unsealed.


## Prompt corrections

None.
