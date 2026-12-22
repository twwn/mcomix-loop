"""Screenshot of the main window for docs/images.

Run from the checkout:
  timeout -k 5 60 env -u WAYLAND_DISPLAY GDK_BACKEND=x11 LANG=C.UTF-8 LC_ALL=C.UTF-8 LANGUAGE=en \
    xvfb-run -a -s '-screen 0 1920x1080x24' python3 <this> <outdir>
Opens test/files/pepper-and-carrot at pages 2-3 in double page mode, at
1280x800, and writes <outdir>/mcomix-mainwindow.png; then fills a
library with four books cut from the same archive, each starting on
another page, and writes <outdir>/mcomix-library.png: the main window
at 960x620 showing it, with the list of collections;
Probe.test_continuous writes <outdir>/mcomix-continuous.png, pages 2-3
as one strip at 60 per cent width.  All
are full colour: run pngquant --speed 1 on them before committing.
Add a test name (Probe.test_library) after <outdir> to take one alone.
"""
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.getcwd())
OUT = sys.argv.pop(1)
ONLY = sys.argv[1:]

from gi.repository import Gtk  # noqa: E402

from test import MComixTest, wait_for, pump  # noqa: E402
from mcomix import constants, icons, keybindings, main, theme  # noqa: E402
from mcomix.preferences import prefs  # noqa: E402

SHELF = (1800, 1230)
LIBRARY = (960, 620)
EDITOR = (960, 540)
BOOK = os.path.join(os.getcwd(), 'test', 'files', 'pepper-and-carrot',
                    'Pepper-and-Carrot_E01_The-Potion-of-Flight.cbz')


class Probe(MComixTest):

    def test_main_window(self):
        for directory in (constants.CONFIG_DIR, constants.DATA_DIR,
                          constants.THUMBNAIL_PATH):
            os.makedirs(directory, exist_ok=True)
        prefs['show toolbar'] = True
        prefs['show menubar'] = True
        prefs['show statusbar'] = True
        prefs['show thumbnails'] = True
        prefs['default double page'] = True
        prefs['smart thumb bg'] = True
        prefs['window width'] = 1280
        prefs['window height'] = 800
        prefs['colour scheme'] = theme.LIGHT
        theme.follow_theme()
        icons.load_icons()
        keybindings._manager = None
        window = main.MainWindow(open_path=BOOK)
        main.set_main_window(window)
        try:
            window.set_decorated(False)
            window.set_default_size(1280, 800)
            window.present()
            pump(2000)
            window.set_page(2)
            pump(2000)
            wait_for(lambda: False, seconds=3)
            pump(2000)
            print('size', window.get_width(), window.get_height(), flush=True)
            raw = os.path.join(OUT, 'raw.png')
            subprocess.run(['import', '-window', 'root', raw], check=True)
            subprocess.run(['magick', raw, '-crop', '1280x800+0+0', '+repage',
                            os.path.join(OUT, 'mcomix-mainwindow.png')],
                           check=True)
            os.remove(raw)
        finally:
            window.terminate_program()
            window.destroy()
            main.set_main_window(None)
            pump(2000)


    def test_continuous(self):
        for directory in (constants.CONFIG_DIR, constants.DATA_DIR,
                          constants.THUMBNAIL_PATH):
            os.makedirs(directory, exist_ok=True)
        prefs['show toolbar'] = True
        prefs['show menubar'] = True
        prefs['show statusbar'] = True
        prefs['show thumbnails'] = True
        prefs['default double page'] = False
        prefs['continuous mode'] = True
        prefs['continuous width'] = 60
        prefs['smart thumb bg'] = True
        prefs['window width'] = 1280
        prefs['window height'] = 800
        prefs['colour scheme'] = theme.LIGHT
        theme.follow_theme()
        icons.load_icons()
        keybindings._manager = None
        window = main.MainWindow(open_path=BOOK)
        main.set_main_window(window)
        try:
            window.set_decorated(False)
            window.set_default_size(1280, 800)
            window.present()
            pump(2000)
            window.set_page(2)
            pump(2000)
            wait_for(lambda: False, seconds=2)
            window.scroll(0, 800)
            pump(2000)
            wait_for(lambda: False, seconds=3)
            pump(2000)
            print('size', window.get_width(), window.get_height(), flush=True)
            raw = os.path.join(OUT, 'raw.png')
            subprocess.run(['import', '-window', 'root', raw], check=True)
            subprocess.run(['magick', raw, '-crop', '1280x800+0+0', '+repage',
                            os.path.join(OUT, 'mcomix-continuous.png')],
                           check=True)
            os.remove(raw)
        finally:
            window.terminate_program()
            window.destroy()
            main.set_main_window(None)
            pump(2000)

    def test_edit_archive(self):
        """The archive editor in the place of the pages, three pages
        selected, in the light scheme, at EDITOR:
        mcomix-edit-archive.png."""
        from mcomix import edit_panel
        for directory in (constants.CONFIG_DIR, constants.DATA_DIR,
                          constants.THUMBNAIL_PATH):
            os.makedirs(directory, exist_ok=True)
        prefs['colour scheme'] = theme.LIGHT
        prefs['show toolbar'] = True
        prefs['show menubar'] = True
        prefs['show statusbar'] = True
        prefs['show thumbnails'] = False
        prefs['window width'], prefs['window height'] = EDITOR
        theme.follow_theme()
        icons.load_icons()
        keybindings._manager = None
        window = main.MainWindow(open_path=BOOK)
        main.set_main_window(window)
        try:
            window.set_decorated(False)
            window.set_default_size(*EDITOR)
            window.present()
            pump(2000)
            wait_for(lambda: window.imagehandler.get_number_of_pages() > 2,
                     10)
            edit_panel.open_editor(None, window)
            pump(2000)
            panel = window.built_panel(edit_panel.EditPanel)
            grid = panel._image_area._grid
            wait_for(lambda: grid.model.get_n_items() > 3, 10)
            wait_for(lambda: all(item.thumbnail is not None
                                 for item in grid.each_item()), 20)
            grid.select_positions([1, 2, 3])
            subprocess.run(['xdotool', 'mousemove', '1900', '1060'])
            wait_for(lambda: False, seconds=3)
            pump(2000)
            print('editor', window.get_width(), window.get_height(),
                  flush=True)
            raw = os.path.join(OUT, 'raw.png')
            subprocess.run(['import', '-window', 'root', raw], check=True)
            subprocess.run(['magick', raw, '-crop', '%dx%d+0+0' % EDITOR,
                            '+repage',
                            os.path.join(OUT, 'mcomix-edit-archive.png')],
                           check=True)
            os.remove(raw)
        finally:
            window.terminate_program()
            window.destroy()
            main.set_main_window(None)
            pump(2000)

    def test_library(self):
        """The main window with no book open, in the light scheme: the
        library in the place of the pages, with the list of collections
        beside the covers, at LIBRARY: mcomix-library.png."""
        import zipfile
        from mcomix import constants as consts
        from mcomix.library import backend as library_backend
        from mcomix.library import view as library_view
        for directory in (consts.CONFIG_DIR, consts.DATA_DIR,
                          consts.THUMBNAIL_PATH):
            os.makedirs(directory, exist_ok=True)
        prefs['colour scheme'] = theme.LIGHT
        prefs['show toolbar'] = True
        prefs['show menubar'] = True
        prefs['show statusbar'] = True
        prefs['window width'], prefs['window height'] = LIBRARY
        prefs['library cover size'] = 150
        prefs['show library sidebar'] = True
        prefs['last library collection'] = consts.COLLECTION_ALL
        theme.follow_theme()
        icons.load_icons()
        keybindings._manager = None
        with zipfile.ZipFile(BOOK) as source:
            pages = sorted(name for name in source.namelist()
                           if name.endswith('.jpg'))
            books = []
            for start in range(len(pages)):
                path = os.path.join(self.tmp_dir,
                                    'Pepper-and-Carrot_E01_%d.cbz' % (start + 1))
                with zipfile.ZipFile(path, 'w') as book:
                    for name in pages[start:]:
                        book.writestr(name, source.read(name))
                books.append(path)
        backend = library_backend.LibraryBackend()
        for name in ('Manga', 'Western', 'Pepper&Carrot'):
            backend.add_collection(name)
        pepper = backend.get_collection_by_name('Pepper&Carrot').id
        for path in books:
            backend.add_book(path, pepper)
        if os.environ.get('SHOT_FOLDERS'):
            # The Folders section: the books' folder watched.
            backend.watchlist.add_directory(self.tmp_dir)
            prefs['last library collection'] = consts.COLLECTION_FOLDERS
        backend.close()
        window = main.MainWindow()
        main.set_main_window(window)
        try:
            window.set_decorated(False)
            window.set_default_size(*LIBRARY)
            window.present()
            pump(2000)
            wait_for(lambda: window.panel_shown(
                library_view.LibraryView) is not None, 10)
            view = window.panel_shown(library_view.LibraryView)
            area = view.book_area
            covers = area._covers
            wait_for(lambda: covers.model.get_n_items() == len(books), 10)
            wait_for(lambda: all(item.thumbnail is not None
                                 for item in covers.each_item()), 20)
            if os.environ.get('SHOT_FOLDERS'):
                tree = view.collection_area._list
                for row in list(tree.each_row()):
                    if row.collection == consts.COLLECTION_FOLDERS:
                        tree.toggle_expanded(row)
            covers.select_positions([1])
            area._mark_books(True)
            pump(2000)
            wait_for(lambda: all(item.thumbnail is not None
                                 for item in covers.each_item()), 20)
            # None selected: the status bar counts the books rather than
            # naming the temporary folder one is in.
            covers.select_positions([])
            # Off the window, or a tooltip stands in the shot.
            subprocess.run(['xdotool', 'mousemove', '1900', '1060'])
            wait_for(lambda: False, seconds=3)
            pump(2000)
            print('library', window.get_width(), window.get_height(),
                  [item.thumbnail is not None for item in covers.each_item()],
                  flush=True)
            raw = os.path.join(OUT, 'raw.png')
            subprocess.run(['import', '-window', 'root', raw], check=True)
            subprocess.run(['magick', raw, '-crop', '%dx%d+0+0' % LIBRARY,
                            '+repage', os.path.join(OUT, 'mcomix-library.png')],
                           check=True)
            os.remove(raw)
        finally:
            window.terminate_program()
            window.destroy()
            main.set_main_window(None)
            pump(2000)

    def test_shelf(self):
        """The main window with no book open, pitch black: the library's
        covers.  SHELF_COVERS names a folder of pictures, each the cover
        of one book, shown in the order of their names.  At 1800x1230 and the cover sizes of a 1080-pixel screen,
        reduced to 1280 wide: mcomix-covers.png.  SHELF_SELECT, a
        position, selects that cover."""
        import zipfile
        from mcomix.library import backend
        from mcomix import preview
        preview.screen_factor = lambda widget: 1.0
        folder = os.environ['SHELF_COVERS']
        for directory in (constants.CONFIG_DIR, constants.DATA_DIR,
                          constants.THUMBNAIL_PATH):
            os.makedirs(directory, exist_ok=True)
        prefs['show toolbar'] = True
        prefs['show menubar'] = True
        prefs['show statusbar'] = True
        prefs['library cover size'] = constants.SIZE_NORMAL
        prefs['colour scheme'] = theme.BLACK
        prefs['window width'], prefs['window height'] = SHELF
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
        window = main.MainWindow()
        main.set_main_window(window)
        try:
            window.set_decorated(False)
            window.set_default_size(*SHELF)
            window.present()
            pump(2000)
            wait_for(lambda: window._shelf is not None, 10)
            if os.environ.get('SHELF_SELECT'):
                # One cover picked out, to show what a selection is.
                covers = window._shelf.book_area._covers
                wait_for(lambda: all(item.thumbnail is not None
                                     for item in covers.each_item()), 20)
                covers.select_positions([int(os.environ['SHELF_SELECT'])])
            subprocess.run(['xdotool', 'mousemove', '2380', '1690'])
            wait_for(lambda: False, seconds=12)
            pump(2000)
            print('shelf', window.get_width(), window.get_height(), flush=True)
            raw = os.path.join(OUT, 'raw.png')
            subprocess.run(['import', '-window', 'root', raw], check=True)
            subprocess.run(['magick', raw, '-crop', '%dx%d+0+0' % SHELF,
                            '+repage', '-filter', 'Lanczos', '-resize', '1280x',
                            os.path.join(OUT, 'mcomix-covers.png')], check=True)
            os.remove(raw)
        finally:
            window.terminate_program()
            window.destroy()
            main.set_main_window(None)
            pump(2000)


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0]] + (ONLY or ['Probe']), exit=False)
    sys.stdout.flush()
    os._exit(0)
