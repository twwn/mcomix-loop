---
type: Iteration Notes
---
## Gate numbers as of 100342ab (seed from another installation; re-baseline)

    100342ab        suite 5048 passed, 3 skipped, 10 xfailed (3718 subtests; was 6089 at 018ae57f before the test review); flake8 silent; mypy OK in 193 files. Slowest test 1.5 s; suite about 30 s.
    chooser load    Open dialog, books created in random order (STATE/scratch/chooserspeed/test_zz_dialog.py; copy under test/, LOAD_N, ROUNDS, LOAD_PROFILE; technique gtk-sort-keys-...): 10000 files 647-658 ms at c8313a82, 280-284 at cc88e795, 263-268 at 7b8c1b04.
    library         STATE/probes/bench_library_open.py, 10,000 books (technique "A library of 10,000 books, timed"): at 7eafd472 covers 115 ms, clear 91-94, sort by name 44.9, by date added 18.5-19.1.
    file chooser    3000 files (STATE/scratch/bench_sort.py, copied to test/test_zz_bench.py to run, then deleted): sort by Type 38 ms, Modified 35, Name 22; one search keystroke 65 ms (before cc88e795).
    space-saving    STATE/scratch/shrinkbench, repackbench: survey 8x24 JPEG 1.88 s; shrink 8 books 16.46/12.17 s; lossless 8 PNG books 59.71 s; repack 7z 11.37/5.53/3.01/1.66 s, RAR 10.29/5.14/2.88/1.98 s at 1/2/4/8 at once
    duplicates      mostly-white find() 5.95 s; smooth set 0.89 s, drawn set 1.10 s (STATE/scratch/dupprobe recall: cut covers 33/160 missed)
    floors          Ubuntu 24.04's release pocket (ruling 2026-12-13): Python 3.12, GTK 4.14, GLib 2.80, PyGObject 3.48.2, pycairo 1.25.1, Pillow 10.2.0, Adw 1.5. Venv STATE/scratch/floorsenv (CPython 3.12.14, system GTK 4.24). Pillow 10.2 opens no La TIFF.
    catalogues      24, 972 translated each at c228e714; no new msgids since. mcomix.pot's location comments stale (707 '#:' lines; .po files use --no-location): left unregenerated.
    deprecations    4 names reached (GdkPixbuf only); coverage 96% (at e9303ee2); import mcomix.main 137.0 ms (at 107f30d7)
    code scanning   no open alerts (2026-12-06). CONFIG_FORMAT_VERSION 13; DB_VERSION 15.
    CI      push 3eb1a6ef: Tests, Manual, CodeQL green. Windows tests run 49058429339 now finishes (0223085b's hang fix holds): 4 failed, 4728 passed in 5:51 (log STATE/scratch/win-49058429339.log): leads 1-4.
Quiet iterations: 0

## Campaign

None open.

## Questions for the user

None.

## What the last iteration changed

Nothing on this installation yet. These notes were seeded from another installation; the gate numbers above are that checkout's, and the leads below were true there. Re-baseline the gates on a clean tree, then rewrite this file as your own.

## Leads worth picking up

1. Windows CI (broken gate): test_file_chooser.py test_the_files_open_as_wide_as_in_gtks_chooser - "844 not greater than or equal to 895" on the Windows runner. Read the test's width assumption (font, scrollbar, DPI); log line in STATE/scratch/win-49058429339.log.
2. Windows CI: test_file_browser.py PathBarTest test_a_drive_or_share_mounted_starts_at_its_root_by_its_name - NotADirectoryError WinError 267 for a folder named `smb-share:server=nas,share=comics`: a colon is not allowed in a Windows file name. The test builds a GVfs-style mount folder: guard it to non-Windows, or build the name without a colon on win32.
3. Windows CI: test_edit_dialog.py test_a_page_not_out_of_the_archive_yet_is_saved_once_it_is - PermissionError WinError 32 moving `tmp\mcomix.*\images\02-JPG-RGB.jpg` aside: the page is still open (an extraction or a pixbuf loader holds it). May be a program bug on Windows (saving while a page is open), not only the test's. Technique windows-refuses-to-move-or-replace-an-open-file.
4. Windows CI: test_tiff_archive.py HandlerTest test_a_page_libtiff_will_not_pack_is_written_as_it_is - WinError 32 on `out\page00003.tif`: a TIFF written and still open. Check tiff.py's writer closes each page file (01214c6b, ad299de1 touched it).
5. outside: file_provider.py:288-311 - AppleDouble `._01.jpg` files in a folder book are listed as pages and `._A.cbz` as archives for Next/Previous archive; archive_tools.is_finder_file() (bfea21a9) is used for archive members only. STATE/scratch/sweep/outside/appledouble.py printed `IMAGES ['01.jpg', '02.jpg', '._01.jpg', '._02.jpg']`, `ARCHIVES ['._A.cbz', '._B.cbz', 'A.cbz', 'B.cbz']`. Check the library's folder scan too. Small.
6. windows: file_mover.py:224-231 _move_across_file_systems removes the original and, on failure, the copy with plain os.unlink; Windows refuses a read-only file, so the book ends in both places. Use tools.remove_file() in both. Chain followed by hand. Small.
7. windows: file_handler.py:940 forget_copies() uses shutil.rmtree(ignore_errors=True); a hard-linked read-only copy (libunrar) stays on Windows. tools.remove_tree chmods. STATE/scratch/sweep/windows/forget_readonly.py printed `forget_copies leaves the read-only copy: True`, `tools.remove_tree leaves it: False`. Small.
8. twins: library/book_area.py:2206 - Shift+F2 (Rename archive) does nothing over the library's covers or the shelf; F2 renames the book there. STATE/scratch/sweep/twins/shift_f2.py printed `Shift+F2 handled=False rename_selected calls=0`. Small.
9. docs: docs/install.md:96 - the Windows packages carry no xz program (archive_packer.py:991-996), so name xz among the exceptions. docs/install.md:83 - the libadwaita row names no version; the 2026-12-13 ruling has it state 1.5. Small, one commit each.
10. families (STATE/scratch/clones/families.txt): edit_comment_area._CommentArea and edit_image_area._ImageArea define 9 methods alike (_button_press _create_popup_menu _key_press _undo _redo get_file_listing snapshot restore _edit_dialog), no shared base; bookmark_menu.BookmarksMenu and recent.RecentFilesMenu 4 (_changed _open_activated _rebuild release); file_actions.FileActions and library book_area._BookArea 5. For each: read both, mutate the shared behaviour first, then a base or helper only if it removes real logic; and compare as twins (one handles a key or case the other does not).
11. Win32Popen (process.py:138-217) to subprocess.Popen: windows-tests runs to the end now; do it once leads 1-4 make it green.
- Left of the 2026-12-11 reviews: file_actions.py:792-965 close flow and save_progress.py nested main loop (Large). Packages triage: STATE/scratch/reviews/2026-12-13-packages-triage.md.
- Backlog: STATE/scratch/leads-backlog.md. After every loop commit: `git bundle create /home/<user>/.claude/skills/mcomix-loop/state/scratch/unpushed.bundle origin/main..main`. Commits fcc0c8e1 to f27d9264 (old history) hold tests that write the user's real bookmarks: never run them unsealed.
- ChangeLog draft STATE/scratch/sf/changelog.md: lines for 344fd0e4 and 5104c012 added this iteration.
- GTK bug prompts: STATE/scratch/gtk-prompts (keep), copied to ~/scratch/gtk-prompts.

## Prompt corrections

None.
