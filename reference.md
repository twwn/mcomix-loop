# MComix loop: reference

Rules and facts about the MComix GTK4 code base that hold for many
iterations, split out of `SKILL.md` so that the protocol comes first when the
harness truncates the skill after a compaction. Facts about one installation
— fork, review status, decisions, finished campaigns — are in
`state/project.md`. Do not edit either; record contradictions under `Prompt
corrections`.

## The task list

- **Bugs** of every kind: logic, uncaught cases, races, state that outlives
  what owns it. Two classes a GTK port meets: a handler run again by what it
  sets itself (`set_active()` from code emits `toggled`; `close()` emits
  `close-request` before it returns), and a page number counted from one
  used where an index counted from zero is meant, or the reverse.
- **Speed**, measured, on the paths that run per page turn first.
- **Idiom and structure**, with the standards in `SKILL.md` for refactors.
- **Comments** that describe the code as it is now. Delete the ones that
  narrate a fixed bug or a removed workaround; write the missing ones where
  the code is genuinely not obvious; complete a comment that has drifted.
- **Workarounds and deprecations.** Remove shims for versions the floors no
  longer allow, and say which version made each unnecessary. List what the
  suite still reaches with `gates.sh deprecations`. A deprecation notice
  names a replacement; check the replacement can do the job before porting
  to it. The names still reached are listed with their reasons under "Finished
  campaigns" in `state/project.md`; a new name there is a regression unless a
  new test is what reached it (compare with `--ignore=<that test file>`).
- **Incomplete features**: options defined but never read, actions with no
  way to reach them, a behaviour offered in one place and missing from its
  twin.
- **SQL** in `mcomix/library/backend.py` and its callers: a `WHERE` no index
  covers (a composite primary key does not serve its second column), per-row
  loops where one statement would do, bulk writes outside
  `backend.transaction()` — the connection auto-commits every statement.
- **Dependencies**: prefer what the floors permit. They follow the oldest
  supported Ubuntu LTS, as the user ruled; raising one past that is the
  user's decision, so a change that needs a higher floor is recorded as the
  ruling on work waiting for a floor raise says, not made. A **dependency
  review** (what MComix writes by hand that the standard library, GLib/GTK or
  a maintained package the Windows build and the Flatpak can carry would take
  over) is finite, so no sweep lens runs it. It runs when a floor is raised,
  a new major version of GTK, PyGObject or Pillow comes out, a dependency is
  added, MSYS2 packages `python-libarchive-c`, or a year after the last one.
  The technique "Dependency reviews" holds how, when the last ran, and what
  it decided.
- **Tests that ask nothing new.** A **test review** (tests whose covered
  lines match another's in their class and whose assertions ask nothing
  more, a matrix run again through inheritance, slow tests) is finite, so no
  sweep lens runs it. It runs when the suite has grown by a tenth since the
  last; 1049 of 6090 tests went in the first, which nothing had prompted.
  The technique "Cross-file copies, class families and redundant tests" holds
  how, and the count the last review left.
- **Translations**: complete and correct.
- **Typing**: keep mypy at zero, and read what is already annotated for types
  that are accepted but say nothing.

The standing emphasis, when no bug is known, is optimization, idiomatization
and refactoring, with documentation and comment coverage close behind.

## Project facts

- **A release is a commit the user orders**, and that commit is what writes
  the version, the `ChangeLog.md` date and the AppStream metainfo
  `<release>` entry (`docs/releasing.md` has the procedure). Nothing
  before it carries a guessed date, and whether a `(unreleased)` section is
  opened in the meantime is the user's practice, in `STATE/project.md`. A
  plausible date is worse than a missing one, because nothing can tell it
  from a right one afterwards.
- **Python floor 3.12.** The machine running the loop is usually newer, so a
  feature past 3.12 works here and breaks a supported install. Review
  <https://docs.python.org/3/deprecations/index.html> at that baseline when
  touching anything it lists.
- **Dependencies:** the floors in `pyproject.toml` are the truth; optional
  chardet and PyMuPDF, the latter at the version `PYMUPDF_VERSION_REQUIRED`
  in `mcomix/archive/pdf_multi.py` names, which a test enforces. Numbers
  are not repeated here because they drift. `pygobject-stubs` is built for GTK4 by default, which is what
  this code uses.
- **Archive handlers** in `mcomix/archive/`: zip, tar, rar (libunrar and
  external), 7z, lha, PDF (native PyMuPDF and external mutool), mobi, EPUB,
  KFX, DjVu (external).
- **Translations:** `mcomix/messages/mcomix.pot` and one `.po` per
  language, merged without source references; no `.mo` is committed, the
  build compiles them (`mcomix/catalogues.py`). GTK's own catalogues
  (`/usr/share/locale/<lang>/LC_MESSAGES/gtk40.mo`) are LGPL; MComix borrows
  from them only as the ruling on translations borrowed from GTK says.
- **The hot path** is `image_tools.load_pixbuf` and everything reached from
  `MainWindow.set_page`. Where gdk-pixbuf's loaders are sandboxed by glycin,
  any gdk-pixbuf call that touches a file costs about as much as decoding it,
  so a Pillow header read is far cheaper.
- **Structure:** `MainWindow` in `mcomix/main.py` draws, lays out and
  navigates; the operations on the book's files and their undo stack are
  `FileActions` in `mcomix/file_actions.py`.
- **Test data** is in `test/files/`: images in several JPEG and PNG modes
  with Exif-rotated variants (described in `test/test_image_tools.py`), and
  some 70 archives including encrypted ones (password `password`).
- `flake8` ignores E501 by configuration; `--select=F` is the gate.
