"""Time the library over BOOKS books (env, default 10000) none of whose
files exist: shown the first time (built), hidden and shown again, a
search, the search cleared, a sort by name and by date added, and hidden.
PROFILE=<step> adds cProfile's top 30 of that step in the last round.
Copy to test/test_zz_probe.py and run alone, sealed, under xvfb."""

import cProfile
import os
import pstats
import sqlite3
import statistics
import time

from gi.repository import GLib

from mcomix import constants
from mcomix.library import backend, view as library_view
from mcomix.preferences import prefs

from . import MComixTest, pump, wait_for, wait_frames

BOOKS = int(os.environ.get('BOOKS', '10000'))
ROUNDS = int(os.environ.get('ROUNDS', '5'))


def _ms(start):
    return 1000 * (time.perf_counter() - start)


class Bench(MComixTest):

    def test_bench(self):
        self.prepare_main_window()
        self.open_main_window()
        window = self.window
        pump()
        # Create the database, then fill it behind the backend's back.
        window.show_library()
        pump()
        window.leave_library()
        pump()
        con = sqlite3.connect(constants.LIBRARY_DATABASE_PATH)
        con.executemany(
            'insert into book (name, path, pages, format, size) '
            'values (?, ?, 20, 1, 1000)',
            [('Book %05d.cbz' % i, '/nowhere/shelf %02d/Book %05d.cbz'
              % (i % 50, i)) for i in range(BOOKS)])
        con.commit()
        con.close()
        prefs['last library collection'] = constants.COLLECTION_ALL
        prefs['lib sort key'] = constants.SORT_NAME
        rows = {name: [] for name in ('show', 'covers', 'search', 'clear',
                                      'sort added', 'sort name',
                                      'select all', 'select none', 'hide')}
        wanted = os.environ.get('PROFILE')
        profile = cProfile.Profile()

        def step(name, last, action):
            start = time.perf_counter()
            if last and name == wanted:
                profile.enable()
            action()
            if last and name == wanted:
                profile.disable()
            rows[name].append(_ms(start))

        def count():
            return view.book_area.covers_store().get_n_items()

        for round_ in range(ROUNDS):
            last = round_ == ROUNDS - 1
            start = time.perf_counter()
            step('show', last, window.show_library)
            view = window.panel_shown(library_view.LibraryView)
            if round_ == 0:
                # Shown first on the empty database: read it again.
                view.show_collection(constants.COLLECTION_ALL)
            wait_frames(view, frames=2, seconds=10)
            wait_for(lambda: count() >= BOOKS, seconds=20)
            rows['covers'].append(_ms(start))

            def search(text, expected):
                view._search.set_text(text)
                view._search_changed(view._search)
                wait_for(lambda: expected(count()), seconds=20)
            step('search', last,
                 lambda: search('Book 012', lambda n: n < 200))
            step('clear', last, lambda: search('', lambda n: n >= BOOKS))
            for key, label in ((constants.SORT_LAST_MODIFIED, 'sort added'),
                               (constants.SORT_NAME, 'sort name')):
                def resort(key=key):
                    view.book_area.activate_action('books.sort-key',
                        GLib.Variant('i', key)) or self.fail(key)
                    pump()
                step(label, last, resort)

            def select(everything):
                if everything:
                    view.book_area._covers.selection.select_all()
                else:
                    view.book_area._covers.selection.unselect_all()
                pump()
            step('select all', last, lambda: select(True))
            step('select none', last, lambda: select(False))

            def hide():
                window.leave_library()
                pump()
            step('hide', last, hide)
        print('\n%d books, %d rounds' % (BOOKS, ROUNDS))
        for name, times in rows.items():
            print('%-10s median %7.1f ms  min %7.1f  max %7.1f' % (
                name, statistics.median(times), min(times), max(times)),
                flush=True)
        if wanted:
            pstats.Stats(profile).sort_stats('cumulative').print_stats(
                'mcomix', 30)
        backend._backend = None
        self.close_main_window()
