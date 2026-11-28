---
type: Iteration Notes
---
## Gate numbers as of c01b5641 (seed from another installation; re-baseline)

    pytest -n 8     5609 passed, 3 skipped, 20 xfailed, 49 warnings, 3479 subtests passed in 26.10s at c01b5641 (5607 at 5ee86830, 5598 at 74d3b834)
    floors venv     whole suite 4421 passed, 16 skipped, 20 xfailed at e62965cc (Pillow 10.1.0, PyGObject 3.46.0; STATE/scratch/floorsenv, CPython 3.12.14); gates.sh runs the touched tests there each time
    catalogues      24, 920 translated each, none fuzzy at 5ee86830 (STATE/scratch/table_chain.py; table_dup.py before it)
    flake8 -F       silent over mcomix/ and every test file at c01b5641 (the gate selects F only)
    mypy mcomix     no issues in 187 source files at c01b5641 (PIL.ImageQt not followed: PyQt6 6.12 stubs do not parse)
    deprecations    15 names reached (at 840d5c6d; the listing's 16th line, "The", is pytest-asyncio's)
    coverage        96% of 22357 statements, 814 missed (at e9303ee2)
    import time     mcomix.main 137.0 ms best of five (at 107f30d7); asyncio, concurrent.futures, logging and ssl (23 ms) come in with gi itself
    Windows start   a Wine build of d4f93fd5 loads 116 of its files, 91.1 MB of 191.7, by "Started" (technique "The Windows build"); 167 PE files import 145 DLL names, 0 unresolved at 63e5d0b1
    code scanning   none open on 2026-11-28 (checked at 59a6b828)
    CONFIG_FORMAT_VERSION 13 (since c23c32f2); DB_VERSION 14 (since 3497c70d: table fingerprint)
    release.yml: the scheduled test build passed on 2026-11-23 at dab18f29; the push run at 3c9382d2 (2026-11-23) failed in "Flatpak bundle (x86_64)" only, updating runtimes: "Error: Failed to update org.gnome.Sdk: Invalid cross-device link" (aarch64 passed; a runner fault by its shape). It has not built the code since; next scheduled Monday 2026-11-30.
Quiet iterations: 0

## Campaign

None open.

## Questions for the user

None.

## What the last iteration changed

Nothing on this installation yet. These notes were seeded from another installation; the gate numbers above are that checkout's, and the leads below were true there. Re-baseline the gates on a clean tree, then rewrite this file as your own.

## Leads worth picking up

- Release (project CLAUDE.md pre-checks, run at 74d3b834): no blocker then. CI green at fb94ccd7; 74d3b834, 5ee86830 and c01b5641 are not pushed; no code-scanning alert; tags match origin; flatpak-updates passed 2026-11-23 (next Monday 2026-11-30), fuzz.yml (push only) passed at fb94ccd7; release.yml as under Gate numbers (the user's task above); ChangeLog draft through c01b5641. Re-run the pre-checks before the release commit, which waits on the user's order; after it, empty the draft to its header.
- Follow-ups, only with a reason: the Duplicates window's tick row and Remove button, and the new chain ticks in the shrink window, were not looked at on screen (STATE/probes/screenshots.py); the library window's sidebar is not redrawn when a collection is made over the main window's covers while it is open (shelf.display_collections_kept() does nothing); the shrink's share is of the whole book, so a book of many small pages and one huge one is judged by the whole; the shrink survey counts the shrink alone, not the lossless step ticked beside it.
- Lead 01e (floors, GTK 4.14 popup_at segfault): no crash in nine Tests runs since 07a4e15d (05060348 to fb94ccd7). Done unless it recurs; then have the floors job print a native backtrace (gdb on a core). GTK 4.14.4's gtkpopover.c is STATE/scratch/gtkpopover414.c. No ChangeLog line (rejected.md).
- Lead 00w (Windows hangs): Windows tests passed in full at fb94ccd7. If one hangs again, the faulthandler dumps (test/pytest.ini, faulthandler_timeout = 60) name the stuck threads; the first "quitting waited ... stopped now" AssertionError names the test after the leak.
- Lead 01h: waits on question 21. Measured at 0b9d5f7e (rebuild grey01h.py from: a made 1800x2700 page, line art, text and dot screens on yellowed paper R 0.98 G 0.95 B 0.80, JPEG q90, reread): grey against RGB, WebP lossless 0.40, PNG 0.27, WebP q80 0.91, JPEG q85 0.91. Detector: after a 2 px blur the cast is a shift (Cb sd 4.92, Cr sd 1.97) and no pixel has |Cr-128| > 25, where a red panel over 10 % of the page puts 10.2 % there.
- Lead 01d (4), from the user's answers: libunrar's skipped members (a name with '*', at 52e18c71) read through the outside unrar or 7z where installed. Not found in the log since; check the tree before working it.
- Lead 01c, the duplicate search's follow-ups, only with a reason: the cover is read per book on the search thread (a group of large PDFs is slow to show); fingerprint.make reads the first four pages, so two volumes opening on the same credits could match; no run over a real library of thousands; no format column.
- Lead 0b (mutmut over GTK-free tests; technique; template STATE/scratch/mutmut107b.sh): next bookmark_menu_item.py, message_dialog.py, recent.py, i18n.py (leave out the tests that run children); thumbnail_tools.py overran 520 s at 455 of 1078 (split with -k); library/backend.py is too large for one run. Prove a survivor by hand-applying it; kills through GTK tests prove nothing.
- Lead 41, the user's order of 2026-11-18 (ruling): when no other lead can be worked, look for something to optimise or refactor (technique "Refactor and optimisation looks" holds what was searched). Fruitless looks in a row: 0; at 3, run the pre-release checks, report blockers first, and stop with a notification. Left: _draw_image is 246 lines (split only with a coupling table); get_file_number lists, sorts and stats every sibling on each open (16 ms of 19.5 for 2000 books).
- Only with a reason (each was looked at; details in git log and rejected.md): WebP pages (check_room_for counts each PNG once; the open book's PNGs are converted again on each save; ComicInfo sizes stale); write-turn (double page, continuous mode, TIFF/PNG/WebP not offered); the recorded-volume rule (a book never found since keeps the folder rule; a Linux USB drive back under a new number with no other book stays); missing books (a folder deleted outside MComix stays until removed by hand; no tooltip on a faded cover); the shelf (Ctrl+F stays after a book is opened; collection list flat; search ignores the collection picked).
- Only with a reason, older: long translations in preferences_dialog.py's 35 fixed labels; Wine's hang in BookAreaPropertiesTest alone; Go back's BackMouse still turns a page; chapters (mutool lists no outline, KFX passes none, no next/previous chapter key); Windows start-up 91.1 MB before the window (needs Windows to measure); filehandler.wait_for_files() before a save waits without the dialog; drag edge scrolling unverified on a real drag (ask the user whether it works); the user's "[Errno 2]" damaged-page error never reproduced (ask for format and debug log if it recurs); the reader's OOM fixed in 88519b5a (if growth recurs, ask for `grep -E 'RssAnon|Threads' /proc/<pid>/status` every 2 s and a run with GSK_RENDERER=cairo).
- Scheduled runs: fuzz.yml runs on push only (ruling); a fuzzing failure's input is artifact crashes-<target>: fix it and add it to fuzz/regressions/<target>/. Flatpak updates: `gh api repos/twwn/mcomix/check-runs/<job id>/annotations` for the beta's notice. SignPath wiring once the user has the organisation.
- Keep STATE/scratch/sf/changelog.md current: through c01b5641.

## Prompt corrections

None.
