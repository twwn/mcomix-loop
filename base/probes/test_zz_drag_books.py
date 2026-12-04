"""Probe: books dragged with a real pointer onto a main window.

Copy into test/, run through drag_books.sh, remove after.  ROLE is
sender or receiver; FROM is shelf or library (the covers the sender
shows); the sender with FROM=own drags from its library window onto its
own main window, FROM=self from its shelf onto itself.  Prints OPENED
with what each window was asked to open."""
import os
import time
import unittest.mock

from mcomix import constants, icons, main
from mcomix.library import backend, main_dialog
from mcomix.preferences import prefs
from . import MComixTest, get_testfile_path, pump, wait_for

ROLE, FROM = os.environ.get('ROLE'), os.environ.get('FROM')


class Probe(MComixTest):

    def test_it(self):
        for d in (constants.CONFIG_DIR, constants.DATA_DIR,
                  constants.THUMBNAIL_PATH):
            os.makedirs(d, exist_ok=True)
        icons.load_icons()
        prefs['window width'], prefs['window height'] = 600, 500
        if ROLE == 'sender':
            for name in ('01-ZIP-Normal.zip', '02-TAR-Normal.tar'):
                backend.LibraryBackend().add_book(
                    get_testfile_path('archives', name))
        window = main.MainWindow()
        main.set_main_window(window)
        opened = []
        patch = unittest.mock.patch.object(
            window.filehandler, 'open_file',
            side_effect=lambda *a, **k: opened.append(a) or True)
        patch.start()
        window.set_title('probe-' + ROLE)
        if ROLE == 'sender' and FROM in ('library', 'own'):
            main_dialog.open_dialog(None, window)
            main_dialog._dialog.set_title('probe-library')
            main_dialog._dialog.set_default_size(600, 500)
            main_dialog._dialog.book_area.display_covers(
                constants.COLLECTION_ALL)
        end = time.time() + 14
        while time.time() < end:
            pump()
            time.sleep(0.01)
        if ROLE == 'sender':
            area = main_dialog._dialog.book_area if FROM in (
                'library', 'own') else window.shelf.book_area \
                if hasattr(window, 'shelf') else None
            print('SELECTED', area and area._selected_paths())
        print('OPENED', ROLE, [os.path.basename(str(a[0])) for a in opened])
        patch.stop()
        main_dialog._close_dialog()
        window.destroy()
        main.set_main_window(None)
        backend.LibraryBackend().close()
