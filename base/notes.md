---
type: Iteration Notes
---
## Gate numbers as of eed01b9d (seed from another installation; re-baseline)

    eed01b9d        run on its tree before the commit: 20 failed (question 32: 19 test_pdf_multi, 1 test_kfx), 5708 passed, 7 skipped, 12 xfailed, 2290 subtests in 27.21s; floors 168 passed; slow 3 x 168 (test_library_backend.py); flake8 silent; mypy OK in 187 files; the suite under bwrap with a tmpfs over a scratch folder: the same 20 and 5708
    f27d9264        run on its tree before the commit: 20 failed (question 32: 19 test_pdf_multi, 1 test_kfx), 5707 passed, 7 skipped, 12 xfailed, 2290 subtests in 26.04s; floors 418 passed; slow 3 x 418 (test_archive_packer, test_edit_dialog, test_library_backend, test_webp_books); flake8 silent; mypy OK in 187 files; catalogues 24, 931 translated each; Wine 58 passed, 2 skipped (classes of the new tests)
    42a5362b        run on its tree before the commit: 20 failed (question 32: 19 test_pdf_multi, 1 test_kfx), 5698 passed, 7 skipped, 12 xfailed, 2287 subtests in 25.61s; floors 11 passed; slow 3 x 11 (test_view_actions.py); flake8 silent; mypy OK in 187 files. Other numbers below are b1b2f709's.
    pytest -n 8     20 failed (PyMuPDF, question 32), 5697 passed, 7 skipped, 12 xfailed, 55 warnings, 2287 subtests in 25.53s, run on b1b2f709's tree before its commit (7018969c + the change). f78fd192's new picture came after; test_wiki passed then (42 passed). flake8 silent, mypy OK in 187 files
    floors          135 passed, 1 skipped (test_collection_area, test_library_types, test_shelf); slow 3 x 136 passed
    floors venv     whole suite 4421 passed, 16 skipped, 20 xfailed at e62965cc (Pillow 10.1.0, PyGObject 3.46.0; STATE/scratch/floorsenv, CPython 3.12.14); gates.sh runs the touched tests there each time (test_edit_dialog.py: 94 passed at 4254da92)
    catalogues      24, 929 translated each at b1b2f709
    flake8 -F       silent over mcomix/ and every test file at a16f7c0a (the gate selects F only)
    mypy mcomix     no issues in 187 source files at a16f7c0a (PIL.ImageQt not followed: PyQt6 6.12 stubs do not parse)
    deprecations    15 names reached (at 840d5c6d; the listing's 16th line, "The", is pytest-asyncio's)
    coverage        96% of 22357 statements, 814 missed (at e9303ee2)
    import time     mcomix.main 137.0 ms best of five (at 107f30d7); asyncio, concurrent.futures, logging and ssl (23 ms) come in with gi itself
    Windows start   a Wine build of d4f93fd5 loads 116 of its files, 91.1 MB of 191.7, by "Started" (technique "The Windows build"); 167 PE files import 145 DLL names, 0 unresolved at 63e5d0b1
    code scanning   no open alerts listed 2026-12-03; Scorecard's analysis 2298489904 (822c61b4) stands at "Unknown Error" (lead 01q)
    CONFIG_FORMAT_VERSION 13 (since c23c32f2); DB_VERSION 14 (since 3497c70d: table fingerprint)
    CI at 822c61b4: green everywhere. Worktree and local branch loop/flatpak-updates removed; origin still has loop/flatpak-updates.
Quiet iterations: 0

## Order of work

The release 26.12 is out (2026-11-30). The freeze on new features that preceded it has ended; leads go by the usual order again.

## Campaign

None open.

## Questions for the user

None.

## What the last iteration changed

Nothing on this installation yet. These notes were seeded from another installation; the gate numbers above are that checkout's, and the leads below were true there. Re-baseline the gates on a clean tree, then rewrite this file as your own.

## Leads worth picking up

- Commits fcc0c8e1 to f27d9264 hold tests that write the user's real bookmarks. Since 2026-12-04 gates.sh and every run of MComix code go through sealed.sh, which hides them at any commit; never run those commits' tests any other way.
- Lead 01s: test_edit_dialog.py EditArchiveDialogTest test_a_page_is_saved_from_the_page_menu fails at random under -n 8 with "left on screen: MessageDialog". Seen once at f199bc55 (an export, fewer than 40 runs) and twice in 19 runs of the four files with f27d9264's change. Not yet diagnosed: name the dialog's text first (print it in _no_window_left_on_screen).
- The GTK prompts the user asked for (2026-12-03) are done: STATE/scratch/gtk-prompts/README.md, 9 in current/ and 4 in older/, each with its status on the release, the maintenance branch and main. Keep that folder (the user hands the files to fresh sessions; nothing in it has been sent upstream). Not checked there: which old branches GNOME still releases. When the user reports one fixed upstream, see whether MComix' workaround can go.
- Lead 01r: `tools.trash_refuses()` in a Flatpak may say no where GLib would trash through the portal: GLib uses the trash portal when /.flatpak-info exists, and the rule reads the mounts of the sandbox. Evidence: read of tools.py, untested. Return False there? Check GLib's g_local_file_trash first.
- Lead 01q: re-read Scorecard after the user's run or Monday: `gh api 'repos/twwn/mcomix/code-scanning/analyses?tool_name=Scorecard&per_page=3' --jq '.[]|[.created_at,.error,.commit_sha]|@tsv'` shows a new one with no error.
- Lead 01p: after Monday's flatpak-updates run, `gh run list --repo twwn/mcomix --workflow flatpak-updates.yml --limit 2` success, and `gh run list --repo twwn/mcomix --workflow release.yml --branch flatpak-updates --limit 1`.
- Lead 01n (pushed fix awaits CI): x86_64 Flatpak jobs failed on AWS-hosted runners (us-west-2: 45247609228 attempts 1 and 2, 46532646918, PR #89's 46554161872) with EXDEV in flatpak's update of the image's runtimes; green on Azure ones. 0f597560 puts /var/lib/flatpak on a named volume. Verify on the first x86_64 run whose log says "Region: us-west-2" (or another AWS region): no "Invalid cross-device link" and the bundle built. If Docker's volume copy does not happen under the runner's `--volume` (the update would then find no runtime and install afresh, slower but working), read the step's "Installing" lines. If it still fails, the alternative is FLATPAK_SYSTEM_DIR or `flatpak --user` installs into $GITHUB_WORKSPACE.
- Lead 01o: Tests on PR #90 (run 46554171568, gates on Python 3.15.2): a worker segfaulted in test_file_chooser.py setUp, inside GLib.MainContext.iteration from test/__init__.py:279 pump (via :1248). First sighting; the 3.15 job only. If it recurs, run test_file_chooser.py under Python 3.15 here many times; check GTK chooser teardown of the previous test.

- Lead 01m (after the tag, test-only): test_file_chooser.py _select() (around line 365) retries set_file() only when the selection is non-empty (`if paths and folder ...`). At e1283e42 in CI (gates 3.12, run 46486635238) the selection stayed [] for 10 s on choosing a folder: the load race its docstring describes, ending with nothing selected rather than the first file, which the retry does not cover. First sighting (no other failed Tests run of the last 15 names it); 3 of 3 local runs of the file on taskset -c 0,1 under -n 4 passed. Fix: retry when the shown folder is the target's parent, whatever the selection; to watch it fail, stub the first set_file() to drop the file.

- The ChangeLog audit against the widened ruling is done (hundred-and-thirty-first, subagent, verified): 95 of 98 fix lines name a fault of 26.11.1; 6473f173 now shares 9ccb4f99's Library line, e348d12f ed7783eb's, and the Properties line lost "without empty space below" (7a94f1ab fixes e0181bb6's own regression). The screenshot probe's page 1/4 (the other session) was its 2 s pump before set_page(2) racing the load; at a16f7c0a it shows [2,3 / 4]. Nothing left before the release but its pre-checks.
- Lead 01l, the Replace/Rename follow-ups, only with a reason: in the library, several books failing on taken names get neither (only one alone does); (the loose image's "Rename archive?" title is fixed in 897d8f36); a symbolic link holding the name is not offered for replacing; the replaced file's bookmarks and page marks are not removed (they merge with the moved book's, which suits the usual case of the same book).
- Lead 01j follow-ups, only with a reason: a book trashed by hand while a link to it lies outside the books on show leaves the link dangling (a warning would need a new string in 24 catalogues); a hard link trashed frees no room (the window shows no room saved, so nothing is misreported); the library could refuse a second row for one file on add.

- Release 26.12 is out (see the gate block). Left: close milestone 26.12 if open (`gh api repos/twwn/mcomix/milestones`).
- Follow-ups, only with a reason: the Duplicates window was rendered at 888031dc and looks right (ticks, "the copy to keep", buttons); the new chain ticks in the shrink window were not looked at on screen (STATE/probes/screenshots.py); the library window's sidebar is not redrawn when a collection is made over the main window's covers while it is open (shelf.display_collections_kept() does nothing); the shrink's share is of the whole book, so a book of many small pages and one huge one is judged by the whole; the shrink survey counts the shrink alone, not the lossless step ticked beside it.
- Lead 01e (floors, GTK 4.14 popup_at segfault): no crash in nine Tests runs since 07a4e15d (05060348 to fb94ccd7). Done unless it recurs; then have the floors job print a native backtrace (gdb on a core). GTK 4.14.4's gtkpopover.c is STATE/scratch/gtkpopover414.c. No ChangeLog line (rejected.md).
- Lead 00w (Windows hangs): Windows tests passed in full at fb94ccd7. If one hangs again, the faulthandler dumps (test/pytest.ini, faulthandler_timeout = 60) name the stuck threads; the first "quitting waited ... stopped now" AssertionError names the test after the leak.
- Lead 01h: waits on question 21. Measured at 0b9d5f7e (rebuild grey01h.py from: a made 1800x2700 page, line art, text and dot screens on yellowed paper R 0.98 G 0.95 B 0.80, JPEG q90, reread): grey against RGB, WebP lossless 0.40, PNG 0.27, WebP q80 0.91, JPEG q85 0.91. Detector: after a 2 px blur the cast is a shift (Cb sd 4.92, Cr sd 1.97) and no pixel has |Cr-128| > 25, where a red panel over 10 % of the page puts 10.2 % there.
- Lead 01c, the duplicate search's follow-ups, only with a reason: the cover is read per book on the search thread (a group of large PDFs is slow to show); fingerprint.make reads the first four pages, so two volumes opening on the same credits could match; no run over a real library of thousands; no format column.
- Lead 0b (mutmut over GTK-free tests; technique; template STATE/scratch/mutmut107b.sh): recent.py ran at 7874dda6, 183 mutants, 154 killed, 21 survived, 7 timeouts, not triaged (STATE/scratch/mutmut_recent_results.txt, export STATE/scratch/mutmut_recent: move_path 9, add_path 6, paths 5, remove_path 2, _open_in_new_instance 2, __init__ 2, remove_all, release, _rebuild 1 each); then bookmark_menu_item.py, message_dialog.py; i18n.py done (its 50 survivors in rejected.md); thumbnail_tools.py overran 520 s at 455 of 1078 (split with -k); library/backend.py is too large for one run. Prove a survivor by hand-applying it; kills through GTK tests prove nothing.
- Lead 41, the user's order of 2026-11-18 (ruling): when no other lead can be worked, look for something to optimise or refactor (technique "Refactor and optimisation looks" holds what was searched). Fruitless looks in a row: 0; at 3, run the pre-release checks, report blockers first, and stop with a notification. Left: _draw_image is 246 lines (split only with a coupling table).
- Only with a reason (each was looked at; details in git log and rejected.md): WebP pages (check_room_for counts each PNG once; the open book's PNGs are converted again on each save; ComicInfo sizes stale); write-turn (double page, continuous mode, TIFF/PNG/WebP not offered); the recorded-volume rule (a book never found since keeps the folder rule; a Linux USB drive back under a new number with no other book stays); missing books (a folder deleted outside MComix stays until removed by hand; no tooltip on a faded cover); the shelf (Ctrl+F stays after a book is opened; collection list flat; search ignores the collection picked).
- The freeze of 2026-11-30 (question 28): if a dump comes, look first at a worker thread inside GdkPixbuf/glycin and at the main thread in imagehandler.cleanup() joining it, or in file_handler wait_for_files(); both waits are unbounded. Probe (not kept as proving anything): STATE/scratch/freeze/test_zz_probe_freeze.py.
- Only with a reason, older: long translations in preferences_dialog.py's 35 fixed labels; Wine's hang in BookAreaPropertiesTest alone; Go back's BackMouse still turns a page; chapters (mutool lists no outline, KFX passes none, no next/previous chapter key); Windows start-up 91.1 MB before the window (needs Windows to measure); filehandler.wait_for_files() before a save waits without the dialog; drag edge scrolling unverified on a real drag (ask the user whether it works); the user's "[Errno 2]" damaged-page error never reproduced (ask for format and debug log if it recurs); the reader's OOM fixed in 88519b5a (if growth recurs, ask for `grep -E 'RssAnon|Threads' /proc/<pid>/status` every 2 s and a run with GSK_RENDERER=cairo).
- Scheduled runs: fuzz.yml runs on push only (ruling); a fuzzing failure's input is artifact crashes-<target>: fix it and add it to fuzz/regressions/<target>/. Flatpak updates: `gh api repos/twwn/mcomix/check-runs/<job id>/annotations` for the beta's notice. SignPath wiring once the user has the organisation.
- Keep STATE/scratch/sf/changelog.md current: emptied at the release commit e1283e42; add lines for commits after it. Q24 follow-ups, only with a reason: Flatpak to Flatpak through the portal untried; an editor page dropped on its own main window or library takes the temporary link as a book; a paste after the sending book closed finds its links gone and adds nothing (logged).

## Prompt corrections

None.
