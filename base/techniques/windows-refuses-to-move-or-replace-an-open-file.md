---
type: Technique
title: "Windows refuses to move or replace an open file: /proc/self/fd shows it on Linux"
tags: [windows]
sources:
  - { resource: "repo:test/test_main_window.py" }
  - { resource: "repo:.github/workflows/windows-tests.yml" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-25T16:57:36Z" }
---

Windows opens files without FILE_SHARE_DELETE (Python's open() and zipfile included), so a file this process holds open cannot be renamed, moved or replaced there: WinError 32 on a move, WinError 5 on os.replace() over it. Linux allows both, so the suite here never sees it. The first Windows CI run (windows-tests.yml, at 7d665a52) found it for "Move to" and for saving the book, because archive_extractor.Extractor keeps the archive open for as long as the book is.

The Linux-side test: wrap the call that moves or replaces (file_mover.shutil.move, archive_packer.os.replace) and, inside it, list the descriptors of /proc/self/fd whose (st_dev, st_ino) match the file. `_descriptors_on()` in test/test_main_window.py does it; skip the test where /proc/self/fd is missing. On the old code each test found one descriptor.

The fix pattern: FileHandler.release_archive() waits for every member and closes the extractor's archive; Extractor.close() sets _archive to None so the later close of the book does not close it twice. Anything new that moves, renames or writes over the open archive calls release_archive() first.

Other POSIX-only things the Windows run tripped over, to avoid in new tests: os.getuid() (absent; guard with sys.platform first, since skipIf evaluates at import and one AttributeError kills collection of the whole file), os.mkfifo(), chmod-based "unwritable directory" (Windows ignores mode bits on directories), surrogate-escaped file names. chmod(0)-then-os.access() tests skip themselves there already.

## Pillow maps an uncompressed picture's file (834e51e0)

`Image.open(path)` of an uncompressed TIFF, BMP or PPM maps the file when it loads; `with` closes the file but not the map, which goes with the image object. A test whose image sat in a reference cycle held `out\page00003.tif` until `gc.collect()`, and the folder's removal failed with WinError 32 on Windows and under Wine (Wine reproduces it; Linux does not care). A test that reads back a file it then deletes reads it through `io.BytesIO(open(path, 'rb').read())`. Probe: `STATE/scratch/mmapcycle/probe.py` (which formats map; on Pillow 12.3 and 13.0 a plain open, load and close frees at once).

## A thumbnail read in flight (ceae7ab8)

A test that moves an extracted page aside races the thumbnail threads, which may still be reading it: retry the move under `wait_for` until `os.replace` stops raising `PermissionError`, and only then change what the extractor believes.
- (e53a00fa) Removal too: os.remove/os.unlink of a file something holds raises PermissionError with winerror 32. portability.once_closed(attempt) is the retry loop rename_once_closed() uses, for any attempt; tools.remove_tree()'s onexc handler removes a refused file through it after making it writable. Under Wine a page opened with open() and closed by a threading.Timer 50 ms later shows it for real (test_tools.py test_on_windows_a_page_held_open_is_removed_once_closed); on Linux test/__init__.py's held_by_another_process() stands in.
- (at b264fe02) **The trash refuses an open file too**, and has no retry of its own: tools.move_to_trash() first renames the file onto itself through portability.once_closed(), which Windows and Wine refuse with WinError 32 for as long as something has it open, then asks the trash. The tests replace tools._give_to_trash(), so the wait runs in them. Found by the CI as a race between the cover thread and the shrink of a book just added.
