---
type: Iteration Notes
---
## Gate numbers as of 018ae57f (seed from another installation; re-baseline)

    018ae57f        suite 6089 passed, 3 skipped, 12 xfailed (3737 subtests); flake8 silent; mypy OK in 193 files.
    chooser load    Open dialog, books created in random order (STATE/scratch/chooserspeed/test_zz_dialog.py; copy under test/, LOAD_N, ROUNDS, LOAD_PROFILE; technique gtk-sort-keys-...): 10000 files 647-658 ms at c8313a82, 280-284 at cc88e795, 263-268 at 7b8c1b04.
    library         STATE/probes/bench_library_open.py, 10,000 books (technique "A library of 10,000 books, timed"): at 7eafd472 covers 115 ms, clear 91-94, sort by name 44.9, by date added 18.5-19.1.
    file chooser    3000 files (STATE/scratch/bench_sort.py, copied to test/test_zz_bench.py to run, then deleted): sort by Type 38 ms, Modified 35, Name 22; one search keystroke 65 ms (before cc88e795).
    widget walk     main window, median of 200 (bench_menu_walk adapted): walk 0.67/0.67/0.66 ms new/old/new over 800 widgets; _released 0.24/0.23/0.24 ms over 108 (ea36f046).
    space-saving    STATE/scratch/shrinkbench, repackbench: survey 8x24 JPEG 1.88 s; shrink 8 books 16.46/12.17 s; lossless 8 PNG books 59.71 s; repack 7z 11.37/5.53/3.01/1.66 s, RAR 10.29/5.14/2.88/1.98 s at 1/2/4/8 at once
    duplicates      mostly-white find() 5.95 s; smooth set 0.89 s, drawn set 1.10 s (STATE/scratch/dupprobe recall: cut covers 33/160 missed)
    floors          Ubuntu 24.04's release pocket (ruling 2026-12-13): Python 3.12, GTK 4.14, GLib 2.80, PyGObject 3.48.2, pycairo 1.25.1, Pillow 10.2.0, Adw 1.5. Venv STATE/scratch/floorsenv: PyGObject 3.48.2, pycairo 1.25.1, Pillow 10.2.0, CPython 3.12.14, but the system's GTK 4.24. Pillow 10.2 opens no La TIFF (ad299de1's test skips there and under Wine).
    catalogues      24, 972 translated each at c228e714; no new msgids since. mcomix.pot's location comments are stale throughout (regenerating changes 707 '#:' lines; the .po files use --no-location, test_messages compares msgids): left unregenerated.
    deprecations    4 names reached (GdkPixbuf only); coverage 96% (at e9303ee2); import mcomix.main 137.0 ms (at 107f30d7)
    code scanning   no open alerts (2026-12-06). CONFIG_FORMAT_VERSION 13; DB_VERSION 15.
    pyright         STATE/scratch/pyright-now.json at 788407d1: only stub noise and the false positives in REJECTED; technique "pyright-lsp-navigation-and-second-checker".
    CI      push 65770738: Tests green (floors and 3.x fixed). windows-tests hung both on 88bb54ff (run 49045719797, cancelled; log STATE/scratch/win-49045719797.log) and on 65770738 (run 49049957095, still in pytest at 01:51Z after 36 min; times out at about 02:15Z): faulthandler named test_file_browser.py test_a_drive_is_unmounted_or_ejected in file_browser._mount_operation constructing Gtk.MountOperation. Fixed in 0223085b (unpushed; Wine does not reproduce the hang). Manual, CodeQL, Pages, Release build green.
Quiet iterations: 0

## Campaign

None open.

## Questions for the user

None.

## What the last iteration changed

Nothing on this installation yet. These notes were seeded from another installation; the gate numbers above are that checkout's, and the leads below were true there. Re-baseline the gates on a clean tree, then rewrite this file as your own.

## Leads worth picking up

1. outside: file_handler.py:767,776,788 and 1915 - write_fileinfo_file (tools.atomic_write) unguarded on the open path: with the data folder read-only or full, opening a book raises inside FileHandler._listed_contents ("! Callback ... failed: [Errno 13]", file.pickle.*.tmp); the book shows but the rest of the open is skipped (the auditor saw `in recent False`). main.py:2810 guards the same write at quit. Probe: `PYTHONPATH=$PWD timeout -k 5 120 <sealed.sh> env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -d python3 STATE/scratch/sweep/outside/readonly_open.py` printed the PermissionError and `loaded True pages 4`. Small.
2. outside: book_store.py:50-70 - a damaged page_rotations.json / page_marks.json / reading_directions.json reads as empty and the next change overwrites it; preferences, bookmarks and keybindings keep a `.broken` copy first. STATE/scratch/sweep/outside/damaged_store.py printed `file now: { "/books/C.cbz": { "001.jpg": 90 } }`, `kept beside it: ['page_rotations.json']`. Small.
3. outside: file_provider.py:288-311 - AppleDouble `._01.jpg` files in a folder book are listed as pages and `._A.cbz` as archives for Next/Previous archive; archive_tools.is_finder_file() (bfea21a9) is used for archive members only. STATE/scratch/sweep/outside/appledouble.py printed `IMAGES ['01.jpg', '02.jpg', '._01.jpg', '._02.jpg']`, `ARCHIVES ['._A.cbz', '._B.cbz', 'A.cbz', 'B.cbz']`. Check the library's folder scan too. Small.
4. windows: file_mover.py:224-231 _move_across_file_systems removes the original and, on failure, the copy with plain os.unlink; Windows refuses a read-only file (every file off a CD), the copy inherits the attribute from copy2 and its removal is suppressed: the book ends in both places. Use tools.remove_file() in both (it chmods and retries on win32). Chain followed by hand; the auditor's probe was not written. Small.
5. windows: file_handler.py:940 forget_copies() uses shutil.rmtree(ignore_errors=True); a hard-linked copy of a read-only page (libunrar sets it) stays until close on Windows. tools.remove_tree chmods. STATE/scratch/sweep/windows/forget_readonly.py (unlink patched to refuse read-only) printed `forget_copies leaves the read-only copy: True`, `tools.remove_tree leaves it: False`. Small.
6. twins: library/book_area.py:2206 - Shift+F2 (Rename archive in the main window) does nothing over the library's covers or the shelf; F2 renames the book there. STATE/scratch/sweep/twins/shift_f2.py (run with PYTHONPATH, no -I) printed `Shift+F2 handled=False rename_selected calls=0`. Small.
7. docs: docs/install.md:96 says the Windows packages include everything but lha, unzip and DjVuLibre, but they carry no xz program (archive_packer.py:991-996: "not on Windows"), so an edited .tar.xz is written on one core there. Name xz in the exceptions (or bundle xz.exe). Small.
8. docs: docs/install.md:83 - the libadwaita row names no version; the 2026-12-13 ruling has install.md state libadwaita 1.5 (development.md:160 does). Small.
9. Win32Popen (process.py:138-217) to subprocess.Popen(cmd, executable=exe, cwd=workdir, close_fds=True): only once windows-tests is green after 0223085b is pushed. Popen's __del__ warns (ResourceWarning) for a child never waited on; _winapi.CreateProcess is private.
- Left of the 2026-12-11 reviews: file_actions.py:792-965 close flow and save_progress.py nested main loop (Large, high risk). Triage of the packages review: STATE/scratch/reviews/2026-12-13-packages-triage.md (all done or rejected but 12, a floor decision).
- What is left of the chooser load at 10,000 files: profile with LOAD_PROFILE=1 before looking further.
- Browser leads: all done or rejected. Not tried by hand: a real mouse drag out of the chooser.
- The rest of the backlog (Windows/Wine notes, Flatpak run checks, CI watch items, lead 46, 42b, P1 done in eeee7733): STATE/scratch/leads-backlog.md.
- After every loop commit: `git bundle create /home/<user>/.claude/skills/mcomix-loop/state/scratch/unpushed.bundle origin/main..main`. Commits fcc0c8e1 to f27d9264 (old history) hold tests that write the user's real bookmarks: never run those commits' tests except through sealed.sh.
- STATE/scratch/sf/changelog.md: lines added this iteration for 971d5b50, 2fd15dea, ad299de1, 018ae57f; browser line's comment lists 221b070e c8313a82 cc88e795 7b8c1b04 5b89bcc9 0223085b.

## Prompt corrections

None.
