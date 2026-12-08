"""Screenshots of a selected cover among the Shelf's at several sizes.

Run from the checkout, sealed:
  SHELF_COVERS=<covers from synth_covers.py> sealed.sh env -u WAYLAND_DISPLAY \
    GDK_BACKEND=x11 LANG=C.UTF-8 LANGUAGE=en xvfb-run -d \
    -s '-screen 0 1400x1000x24' timeout -k 5 120 python3 <this> <outdir> [<tag>]
For each of the sizes Tiny, Small and Normal, the main window with no
book open (pitch black) shows the covers; the cover at SELECT (default
12) is selected, and <outdir>/sel-<tag>-<size>.png is the window's top
left 900x600.  Prints the selected cell's allocation against its
picture's: the room the selection's ground has round the cover.
"""
import os
import subprocess
import sys
import unittest
import zipfile

sys.path.insert(0, os.getcwd())
OUT = sys.argv.pop(1)
TAG = sys.argv.pop(1) if len(sys.argv) > 1 else 'now'

from test import MComixTest, wait_for, pump  # noqa: E402
from mcomix import constants, icons, keybindings, main, theme  # noqa: E402
from mcomix.library import backend  # noqa: E402
from mcomix.preferences import prefs  # noqa: E402

SELECT = int(os.environ.get('SELECT', '13'))
SIZES = [int(size) for size in
         os.environ.get('SIZES', '80 125 250').split()]
SCHEME = os.environ.get('SCHEME', 'BLACK')


class Probe(MComixTest):

    def test_shots(self):
        folder = os.environ['SHELF_COVERS']
        for directory in (constants.CONFIG_DIR, constants.DATA_DIR,
                          constants.THUMBNAIL_PATH):
            os.makedirs(directory, exist_ok=True)
        prefs['colour scheme'] = getattr(theme, SCHEME)
        prefs['window width'], prefs['window height'] = 1400, 1000
        theme.follow_theme()
        icons.load_icons()
        keybindings._manager = None
        library = backend.LibraryBackend()
        for name in sorted(os.listdir(folder)):
            path = os.path.join(self.tmp_dir,
                                os.path.splitext(name)[0] + '.cbz')
            with zipfile.ZipFile(path, 'w') as book:
                book.write(os.path.join(folder, name), name)
            library.add_book(path)
        library.close()
        if os.environ.get('EXTRA_CSS'):
            from gi.repository import Gdk, Gtk
            provider = Gtk.CssProvider()
            provider.load_from_string(os.environ['EXTRA_CSS'])
            Gtk.StyleContext.add_provider_for_display(
                Gdk.Display.get_default(), provider,
                theme.VIEW_COLOUR_PRIORITY + 1)
        for size in SIZES:
            prefs['library cover size'] = size
            window = main.MainWindow()
            main.set_main_window(window)
            try:
                window.set_decorated(False)
                window.set_default_size(1400, 1000)
                window.present()
                pump(2000)
                wait_for(lambda: window._shelf is not None, 10)
                covers = window._shelf.book_area._covers
                wait_for(lambda: covers.model.get_n_items() > SELECT, 10)
                wait_for(lambda: all(item.thumbnail is not None
                                     for item in covers.each_item()), 20)
                covers.select_positions([SELECT])
                subprocess.run(['xdotool', 'mousemove', '1390', '990'])
                wait_for(lambda: False, seconds=2)
                pump(2000)
                crop = '900x600+0+0'
                for cell in covers._each_cell():
                    if cell.position == SELECT:
                        child = cell.get_parent()
                        ok, outer = child.compute_bounds(window)
                        ok, inner = cell.picture.compute_bounds(window)
                        print('size', size, 'cell', outer.get_width(),
                              outer.get_height(), 'picture',
                              inner.get_width(), inner.get_height(),
                              'at', inner.get_x() - outer.get_x(),
                              inner.get_y() - outer.get_y(), flush=True)
                        # The screen's pixels, at a scale of 2 twice
                        # the bounds' logical ones.
                        k = window.get_scale_factor()
                        w, h = outer.get_width(), outer.get_height()
                        crop = '%dx%d+%d+%d' % (
                            k * 3.4 * w, k * 2.2 * h,
                            k * max(0, outer.get_x() - 1.2 * w),
                            k * max(0, outer.get_y() - 0.6 * h))
                raw = os.path.join(OUT, 'raw.png')
                subprocess.run(['import', '-window', 'root', raw],
                               check=True)
                subprocess.run(['magick', raw, '-crop', crop,
                                '+repage', '-scale', '200%', os.path.join(
                                    OUT, 'sel-%s-%d.png' % (TAG, size))],
                               check=True)
                os.remove(raw)
            finally:
                window.terminate_program()
                window.destroy()
                main.set_main_window(None)
                pump(2000)


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0], 'Probe'], exit=False)
    sys.stdout.flush()
    import atexit
    atexit._run_exitfuncs()
    os._exit(0)
