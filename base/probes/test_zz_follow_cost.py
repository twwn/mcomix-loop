"""Probe: the cost of a watched-folder scan that finds BOOKS (2000)
books moved within the folder, so that every one of them follows
through file_actions.follow_book().

Copy under test/, run alone under xvfb-run, remove.  The database lies
in DBDIR (default: the loop's scratch, on a real disk, since a commit
on tmpfs costs no fsync).  Prints PROBE lines.
"""
import os
import pwd
import shutil
import sqlite3
import time
from unittest import mock

from . import MComixTest

from mcomix import constants
from mcomix import file_actions
from mcomix.library import backend

BOOKS = int(os.environ.get('BOOKS', '2000'))
DBDIR = os.environ.get(
    'DBDIR',
    os.path.join(pwd.getpwuid(os.getuid()).pw_dir,  # HOME is the test's own
                 '.claude/skills/mcomix-loop/state/scratch/followcost'))


class FollowCostProbe(MComixTest):

    def setUp(self):
        super().setUp()
        shutil.rmtree(DBDIR, ignore_errors=True)
        os.makedirs(DBDIR)
        self.addCleanup(shutil.rmtree, DBDIR, True)
        old = constants.LIBRARY_DATABASE_PATH
        constants.LIBRARY_DATABASE_PATH = os.path.join(DBDIR, 'library.db')
        self.addCleanup(setattr, constants, 'LIBRARY_DATABASE_PATH', old)
        self.old_dir = os.path.join(self.tmp_dir, 'shelf', 'Old')
        self.new_dir = os.path.join(self.tmp_dir, 'shelf', 'New')
        os.makedirs(self.old_dir)
        rows = []
        for number in range(BOOKS):
            path = os.path.join(self.old_dir, 'Book %05d.cbz' % number)
            open(path, 'wb').close()
            rows.append(('Book %05d' % number, path, 1, constants.ZIP, 0))
        library = backend.LibraryBackend()
        library.close()
        con = sqlite3.connect(constants.LIBRARY_DATABASE_PATH)
        con.executemany('insert into book (name, path, pages, format, size)'
                        ' values (?, ?, ?, ?, ?)', rows)
        con.commit()
        con.close()
        os.rename(self.old_dir, self.new_dir)
        self.library = backend.LibraryBackend()
        self.addCleanup(self.library.close)

    def _follow_all(self, wrapped):
        names = sorted(os.listdir(self.new_dir))
        pairs = [(os.path.join(self.old_dir, n), os.path.join(self.new_dir, n))
                 for n in names]
        start = time.perf_counter()
        with mock.patch.object(backend, 'LibraryBackend',
                               return_value=self.library):
            if wrapped:
                with self.library.transaction():
                    for old, new in pairs:
                        file_actions.follow_book(old, new)
            else:
                for old, new in pairs:
                    file_actions.follow_book(old, new)
        return (time.perf_counter() - start) * 1000

    def test_probe(self):
        label = 'in one transaction' if os.environ.get('WRAPPED') else 'as now'
        took = self._follow_all(bool(os.environ.get('WRAPPED')))
        moved = self.library.fetchone(
            'select count(*) from book where path like ?',
            (self.new_dir + '%',))
        print('PROBE follow %d books %-20s %9.1f ms (%s moved)' % (
            BOOKS, label, took, moved), flush=True)
