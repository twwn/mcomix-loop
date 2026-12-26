"""Time adding BOOKS books (env, default 1000) to the library of an open
main window, on the disk FOLDER is on (env; /tmp is tmpfs and hides what a
commit costs): the whole batch, the longest the main loop kept a 5 ms timer
waiting, until the covers were drawn too, and the longest one transaction held the database.  PROFILE=1
profiles the last round.

Copy to test/_bench_add_books.py and run, sealed, under xvfb:
    FOLDER=<a folder on a disk> python3 -m pytest test/_bench_add_books.py -q -s
"""

import cProfile
import os
import pstats
import shutil
import tempfile
import time
import zipfile

from gi.repository import GLib, Gtk

from mcomix import constants
from mcomix.library import add_progress_dialog
from mcomix.library import view as library_view

from . import NORMAL_ZIP, MainWindowOpenTest, wait_for

BOOKS = int(os.environ.get('BOOKS', '1000'))
ROUNDS = int(os.environ.get('ROUNDS', '3'))


class Bench(MainWindowOpenTest):

    def setUp(self):
        self.disk = tempfile.mkdtemp(dir=os.environ['FOLDER'])
        self.addCleanup(shutil.rmtree, self.disk)
        super().setUp()

    def prepare_main_window(self):
        # Here, not in the test: the main window opens the database.
        super().prepare_main_window()
        constants.LIBRARY_DATABASE_PATH = os.path.join(self.disk, 'library.db')

    def test_bench(self):
        self.window.actiongroup.get_action('library').activate()
        library = self.window.panel_shown(library_view.LibraryView)
        backend = library.backend
        print()
        print('database', backend.fetchall('pragma database_list')[0][2])
        begin, end = backend.begin_transaction, backend.end_transaction
        held, since = [], [0.0]
        profile = cProfile.Profile()

        def begun():
            since[0] = time.perf_counter()
            begin()

        def ended():
            end()
            held.append(time.perf_counter() - since[0])

        backend.begin_transaction, backend.end_transaction = begun, ended
        for turn in range(ROUNDS):
            paths = []
            for n in range(BOOKS):
                path = os.path.join(self.disk, 'book-%d-%d.cbz' % (turn, n))
                shutil.copy(NORMAL_ZIP, path)
                # A size of its own, as books have: add_book() compares
                # a book with every other of its size.
                with zipfile.ZipFile(path, 'a') as book:
                    book.comment = b'x' * (turn * BOOKS + n + 1)
                paths.append(path)
            # Or the first commits wait for the copies to be written out.
            os.sync()
            wait_for(lambda: False, seconds=0.3)
            held.clear()
            gaps, last = [], [time.perf_counter()]

            def beat():
                now = time.perf_counter()
                gaps.append(now - last[0])
                last[0] = now
                return GLib.SOURCE_CONTINUE

            timer = GLib.timeout_add(5, beat)
            start = time.perf_counter()
            if turn == ROUNDS - 1 and 'PROFILE' in os.environ:
                profile.enable()
            library.add_books(paths)
            wait_for(lambda: not any(
                isinstance(window,
                           add_progress_dialog._AddLibraryProgressDialog)
                for window in Gtk.Window.list_toplevels()), seconds=50)
            took = time.perf_counter() - start
            profile.disable()
            pool = library.book_area._covers._thread
            wait_for(lambda: not pool._orders_queue and not pool._in_hand,
                     seconds=30)
            covers = time.perf_counter() - start
            GLib.source_remove(timer)
            print('%d books: %.0f ms, covers after %.0f ms; timer kept waiting %.0f ms at most, '
                  '%d beats; %d transactions, the longest %.0f ms'
                  % (BOOKS, 1000 * took, 1000 * covers, 1000 * max(gaps), len(gaps),
                     len(held), 1000 * max(held)))
            self.assertIsNotNone(backend.get_book_by_path(paths[-1]))
        if 'PROFILE' in os.environ:
            pstats.Stats(profile).sort_stats('tottime').print_stats(22)
