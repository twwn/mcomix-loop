"""Time opening one book from the library window and from the main
window's shelf, among the covers shown (Enter) and among its folder's
books (CTRL+Enter), over a library of BOOKS (env, default 17000) real,
tiny ZIP books laid out as SERIES (default 300) folders on one shelf,
sorted by Last read, with READ (default 3000) of them read.

Prints, per way of opening: the call itself, the time until the book is
loaded, and the longest stall of the main loop within two seconds after
the call (a 10 ms heartbeat's largest gap).  PROFILE=<way> prints
cProfile's top 40 of that way's call and its stalls.

Copy to test/_bench_open_by_hand.py and run under the gate's xvfb-run:
    timeout -k 5 120 python3 -m pytest test/_bench_open_by_hand.py \
        -q -s -p no:warnings -p no:cacheprovider
"""

import cProfile
import io
import os
import pstats
import sqlite3
import time
import zipfile

from gi.repository import GLib

from mcomix import constants, icons
from mcomix.library import backend, main_dialog
from mcomix.preferences import prefs

from . import MComixTest, pump, wait_for

BOOKS = int(os.environ.get('BOOKS', '17000'))
SERIES = int(os.environ.get('SERIES', '300'))
READ = int(os.environ.get('READ', '3000'))


def _ms(start):
    return 1000 * (time.perf_counter() - start)


class Bench(MComixTest):

    def _build(self):
        root = os.path.join(os.environ['HOME'], 'comics')
        data = io.BytesIO()
        with zipfile.ZipFile(data, 'w') as archive:
            with open(os.path.join(os.path.dirname(__file__), 'files',
                                   'images', '01-JPG-Indexed.jpg'),
                      'rb') as image:
                archive.writestr('01.jpg', image.read())
        data = data.getvalue()
        rows = []
        for number in range(BOOKS):
            folder = os.path.join(root, 'Series %03d' % (number % SERIES))
            os.makedirs(folder, exist_ok=True)
            path = os.path.join(folder, 'Book %05d.cbz' % number)
            with open(path, 'wb') as file:
                file.write(data)
            rows.append(('Book %05d.cbz' % number, path))
        return rows

    def _stalls(self, seconds=2.0):
        """The longest gap between 10 ms heartbeats over <seconds>."""
        beats = [time.perf_counter()]

        def beat():
            beats.append(time.perf_counter())
            return GLib.SOURCE_CONTINUE
        source = GLib.timeout_add(10, beat)
        end = time.perf_counter() + seconds
        context = GLib.MainContext.default()
        while time.perf_counter() < end:
            context.iteration(True)
        GLib.source_remove(source)
        return max(b - a for a, b in zip(beats, beats[1:])) * 1000

    def test_bench(self):
        self.make_user_directories()
        icons.load_icons()
        window = self.open_main_window()
        pump()
        main_dialog.open_dialog(None, window)
        pump()
        main_dialog._close_dialog()
        pump()
        backend._backend = None
        start = time.perf_counter()
        rows = self._build()
        print('\nbuilt %d books in %.0f ms' % (len(rows), _ms(start)))
        con = sqlite3.connect(constants.LIBRARY_DATABASE_PATH)
        con.executemany(
            'insert into book (name, path, pages, format, size) '
            'values (?, ?, 1, 1, 1000)', rows)
        con.executemany(
            'insert into recent (book, page, time_set) values '
            "(?, 1, datetime('now', ?))",
            [(i + 1, '-%d minutes' % i) for i in range(READ)])
        con.commit()
        con.close()
        prefs['last library collection'] = constants.COLLECTION_ALL
        prefs['lib sort key'] = constants.SORT_LAST_READ
        wanted = os.environ.get('PROFILE')
        target = rows[READ // 2][1]

        def book_id(be):
            return be.get_book_by_path(target).id

        ways = os.environ.get('WAYS', 'dialog shown,dialog by hand,'
                              'dialog menu,shelf shown,shelf by hand,'
                              'shelf menu').split(',')
        for way in ways:
            filehandler = window.filehandler
            if filehandler.file_loaded:
                filehandler.close_file()
                pump()
            if way.startswith('dialog'):
                backend._backend = None
                main_dialog.open_dialog(None, window)
                library = main_dialog._dialog
                wait_for(lambda: library.book_area._covers.store
                         .get_n_items() >= BOOKS, seconds=20)
            else:
                library = window._shelf \
                    if window._shelf is not None else None
                if library is None:
                    print('no window.shelf; skipped')
                    continue
                wait_for(lambda: library.book_area._covers.store
                         .get_n_items() > 0, seconds=20)
            pump()
            uid = book_id(library.backend)
            profile = cProfile.Profile()
            if way == wanted:
                profile.enable()
            beats = [time.perf_counter()]

            def beat():
                beats.append(time.perf_counter())
                return GLib.SOURCE_CONTINUE
            source = GLib.timeout_add(10, beat)
            area = library.book_area
            start = time.perf_counter()
            if way.endswith('menu'):
                # What a right click on the cover and the menu entry do.
                position = next(i for i, item in enumerate(area._each_item())
                                if item.uid == uid)
                area._covers.select_and_focus(position)
                area._popup_book_menu(area._covers, 10, 10)
                pump()
                area._popup_actions.activate_action('open-by-hand', None)
                area._book_menu.popdown()
            else:
                library.open_book([uid], among_shown=way.endswith('shown'))
            call = _ms(start)
            wait_for(lambda: filehandler.file_loaded, seconds=20)
            loaded = _ms(start)
            end = time.perf_counter() + 2
            context = GLib.MainContext.default()
            while time.perf_counter() < end:
                context.iteration(True)
            GLib.source_remove(source)
            stall = max(b - a for a, b in zip(beats, beats[1:])) * 1000
            if way == wanted:
                profile.disable()
            print('%-15s call %7.1f ms  loaded %7.1f ms  stall %7.1f ms'
                  % (way, call, loaded, stall))
            if way == wanted:
                pstats.Stats(profile).sort_stats(
                    os.environ.get('SORT', 'cumulative')).print_stats(40)
            if way.startswith('dialog'):
                main_dialog._close_dialog()
                pump()
        self.close_main_window()
