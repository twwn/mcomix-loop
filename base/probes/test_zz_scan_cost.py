"""Probe: the cost of the first watched-folder scan and Clean up after
the upgrade to database version 13, when every book's volume is NULL.

Copy under test/, run alone under xvfb-run, remove.  BOOKS (17000)
empty files in SERIES (300) folders under the test's tmp_dir; the
database lies in DBDIR (default: the loop's scratch, on a real disk,
since a commit on tmpfs costs no fsync).  Prints PROBE lines.
"""
import os
import pwd
import shutil
import sqlite3
import time

from . import MComixTest

from mcomix import constants
from mcomix.library import backend

BOOKS = int(os.environ.get('BOOKS', '17000'))
SERIES = int(os.environ.get('SERIES', '300'))
DBDIR = os.environ.get(
    'DBDIR',
    os.path.join(pwd.getpwuid(os.getuid()).pw_dir,  # HOME is the test's own
                 '.claude/skills/mcomix-loop/state/scratch/scancost'))


class ScanCostProbe(MComixTest):

    def setUp(self):
        super().setUp()
        shutil.rmtree(DBDIR, ignore_errors=True)
        os.makedirs(DBDIR)
        self.addCleanup(shutil.rmtree, DBDIR, True)
        self.enterContext(_patched(constants, 'LIBRARY_DATABASE_PATH',
                                   os.path.join(DBDIR, 'library.db')))
        self.shelf = os.path.join(self.tmp_dir, 'shelf')
        rows = []
        for number in range(BOOKS):
            folder = os.path.join(self.shelf, 'Series %03d' % (number % SERIES))
            os.makedirs(folder, exist_ok=True)
            path = os.path.join(folder, 'Book %05d.cbz' % number)
            open(path, 'wb').close()
            rows.append(('Book %05d' % number, path, 1, constants.ZIP, 0))
        library = backend.LibraryBackend()
        library.close()
        con = sqlite3.connect(constants.LIBRARY_DATABASE_PATH)
        con.executemany('insert into book (name, path, pages, format, size)'
                        ' values (?, ?, ?, ?, ?)', rows)
        con.commit()
        con.close()
        self.library = backend.LibraryBackend()
        self.addCleanup(self.library.close)

    def _forget_volumes(self):
        self.library.execute('update book set volume = null, device = null')

    def _timed(self, label, call):
        start = time.perf_counter()
        call()
        print('PROBE %-34s %8.1f ms' % (
            label, (time.perf_counter() - start) * 1000), flush=True)

    def test_probe(self):
        scan = lambda: self.library.books_missing_from(self.shelf, True)
        self._timed('scan, volumes unknown', scan)
        self._timed('scan, volumes known', scan)
        self._forget_volumes()
        self._timed('clean up, volumes unknown',
                    self.library.clean_collection)
        self._timed('clean up, volumes known', self.library.clean_collection)
        self.library.execute('update book set device = device + 1')
        self._timed('scan, every device changed', scan)


class _patched:

    def __init__(self, target, name, value):
        self.target, self.name, self.value = target, name, value

    def __enter__(self):
        self.old = getattr(self.target, self.name)
        setattr(self.target, self.name, self.value)

    def __exit__(self, *exc):
        setattr(self.target, self.name, self.old)
