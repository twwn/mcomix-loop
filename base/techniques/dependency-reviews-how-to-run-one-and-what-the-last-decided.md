---
type: Technique
title: "Dependency reviews: how to run one, and what the last one decided"
tags: [code]
sources:
  - { resource: "repo:pyproject.toml" }
  - { resource: "repo:docs/install.md" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-13T12:00:00Z" }
---

A dependency review asks what MComix writes by hand that the standard library, GLib/GTK at the floors, or a maintained package could take over. It is finite, so no sweep lens runs it; `reference.md`'s task list says when it runs again: a floor raise, a new major version of GTK, PyGObject or Pillow, an added dependency, MSYS2 packaging `python-libarchive-c`, or a year after the last run. Add each run below, with its date.

- **How (2026-12-11)**: one subagent (sonnet, high), read-only, over `mcomix/` and the build files: `pyproject.toml`, `.github/workflows/release.yml`, `win32/build_pyinstaller.py`, `.github/workflows/windows-tests.yml`, the Flatpak manifest. For each candidate package it took version, licence and release date from PyPI's JSON (`https://pypi.org/pypi/<name>/json`), and whether the Windows build can have it: a `mingw-w64-<name>/PKGBUILD` in msys2/MINGW-packages means MSYS2 UCRT64 packages it, and the Windows packages take nothing else. A package the Windows build cannot carry, or whose licence does not mix with GPL-2.0-or-later, is no candidate. Its verdicts are claims, checked by the main thread like a sweep's leads: of the six it ranked "replace" or "maybe", two fell once the code was read, and its biggest find was a gap, not a hand-written part.
- **The run of 2026-12-11**, by verdict as checked:
  - Done: the Windows packages lacked chardet, which `docs/install.md` said they carry (018ae57f).
  - A lead, held until the windows-tests job is green: `process.Win32Popen` (about 80 lines of ctypes CreateProcessW) by `subprocess.Popen` with its creation flags; check that no handles are inherited (`close_fds=True`).
  - Fell (rejected.md, the lines that say "2026-12-11 dependencies review"): `find_executable` by `shutil.which`; the XDG directories by `GLib.get_user_config_dir()` and kin.
  - Open, not tried: libarchive through `libarchive-c` for 7z, LHA and the ZIP fallback (`sevenzip_external.py` parses `7z l -slt`). The largest saving, but the binding is not in MSYS2, and encrypted 7z, PPMd and AES still need the 7z program, so it stays as a fallback: only a prototype measured against the fuzz corpus, once MSYS2 packages the binding. Also the PNG and GIF header reading in `archive_packer.py` by Pillow (`size`, `n_frames`): low value, and `n_frames` seeks through every frame of a GIF, which the hand parser avoids; measure on a large animated GIF first.
  - Kept, with why no package serves: RAR through libunrar (`rarfile` only wraps the programs, without the volume and password callbacks); the KFX Ion reader (`amazon.ion` is not in MSYS2); MOBI (the wrappers are GPL-3 and unmaintained); EPUB (EbookLib is AGPL and far larger); type sniffing (`filetype` and `python-magic` know no KFX, MOBI or DjVu bundles); natural sort (`natsort` could change page order); the duplicate finder (`imagehash` needs numpy, scipy and PyWavelets and handles no rotation or borders); the thumbnail store (GnomeDesktop's factory is not on Windows); the SQLite layer; preferences and keybindings (GSettings would break the Windows build); ComicInfo (`defusedxml` is not in MSYS2, and Python 3.12's expat limits entity expansion); jpegtran turns (no binding); the worker pool (`concurrent.futures` has no sorted, unique or narrow-first order); encoding guesses (chardet plus `best_decoding`); DjVu (`python-djvulibre` is barely maintained); the WebP and AVIF conversion (orchestration around Pillow).
  - On the record only: PyMuPDF is AGPL-3.0 and MComix GPL-2.0-or-later; pypdfium2 has Windows wheels but no MSYS2 package.
