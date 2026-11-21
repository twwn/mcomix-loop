"""Probe: a real CTRL+double click on a library cover opens the book once,
without the covers shown as its neighbours; a plain double click opens it
among them.  Copy under test/ as test_zz_ctrl_double_click.py, run alone
under xvfb-run, remove after."""
import os, subprocess, time
from gi.repository import Graphene, Gtk
from . import MComixTest, get_testfile_path, pump, wait_for
from mcomix import constants, icons, main
from mcomix.library import main_dialog


def spin(n):
    for _ in range(n):
        pump(); time.sleep(0.02)


class Probe(MComixTest):
    def test_ctrl_double_click(self):
        for d in (constants.CONFIG_DIR, constants.DATA_DIR, constants.THUMBNAIL_PATH):
            os.makedirs(d, exist_ok=True)
        icons.load_icons()
        window = main.MainWindow()
        main.set_main_window(window)
        window.present()
        spin(30)
        try:
            main_dialog.open_dialog(None, window)
            lib = main_dialog._dialog
            for name in ('01-ZIP-Normal.zip', '02-TAR-Normal.tar'):
                lib.backend.add_book(get_testfile_path('archives', name))
            lib.book_area.display_covers(constants.COLLECTION_ALL)
            covers = lib.book_area._covers
            wait_for(lambda: len(list(covers.each_item())) == 2, seconds=10)
            spin(50)
            calls = []
            lib.open_book = lambda books, keep_library_open=False, among_shown=True: \
                calls.append((list(books), keep_library_open, among_shown))
            root = covers.get_root()
            xid = root.get_surface().get_xid()
            subprocess.run(['xdotool', 'windowfocus', '--sync', str(xid)])
            spin(10)
            # The first cover's middle, in the window's surface.
            child = covers.get_first_child()
            while child is not None and covers.position_at(
                    *self._centre(child, covers)) != 0:
                child = child.get_next_sibling()
            x, y = self._centre(child, covers)
            ok, point = covers.compute_point(root, Graphene.Point().init(x, y))
            sx, sy = root.get_surface_transform()
            wx, wy = int(point.x + sx), int(point.y + sy)
            print('PROBE point', covers.position_at(x, y), wx, wy)
            for held in (None, 'ctrl'):
                calls.clear()
                subprocess.run(['xdotool', 'mousemove', '--window', str(xid), str(wx), str(wy)])
                spin(5)
                if held:
                    subprocess.run(['xdotool', 'keydown', held]); spin(5)
                subprocess.run(['xdotool', 'click', '--repeat', '2', '--delay', '80', '1'])
                spin(20)
                if held:
                    subprocess.run(['xdotool', 'keyup', held]); spin(5)
                print('PROBE', held, calls, 'selected', covers.get_selected_positions())
                spin(30)
        finally:
            main_dialog._close_dialog()
            for w in Gtk.Window.list_toplevels():
                if isinstance(w, main_dialog._LibraryDialog): w.destroy()
            window.terminate_program(); window.destroy(); main.set_main_window(None); pump()

    @staticmethod
    def _centre(child, covers):
        ok, bounds = child.compute_bounds(covers)
        return (bounds.get_x() + bounds.get_width() / 2,
                bounds.get_y() + bounds.get_height() / 2)
