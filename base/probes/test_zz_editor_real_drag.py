import os
import subprocess
import time
import zipfile

import gi
gi.require_version("GdkX11", "4.0")
from gi.repository import GdkX11, Graphene  # noqa: F401

from . import MComixTest, get_testfile_path, pump, wait_for

from mcomix import edit_dialog


def settle(n=25):
    for _ in range(n):
        pump()
        time.sleep(0.02)


def xdo(*args):
    r = subprocess.run(['xdotool', *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        print('XDO FAIL', args, r.stderr)
    return r.stdout


class Probe(MComixTest):

    def setUp(self):
        super().setUp()
        book = os.path.join(self.tmp_dir, 'book.cbz')
        import io
        from PIL import Image
        with zipfile.ZipFile(book, 'w') as z:
            for i in range(1, 9):
                data = io.BytesIO()
                Image.new('RGB', (100 + i, 50)).save(data, 'PNG')
                z.writestr('p%02d.png' % i, data.getvalue())
        self.book = book
        self.prepare_main_window()
        self.open_main_window(open_path=book)
        self.wait_for_pages()
        self.dialog = edit_dialog._EditArchiveDialog(self.window)
        self.dialog.set_title('PROBEEDIT')
        self.dialog.present()
        edit_dialog._dialog = self.dialog
        settle()

    def tearDown(self):
        if edit_dialog._dialog is not None:
            self.dialog.destroy()
        edit_dialog.close_dialog()
        self.close_main_window()
        super().tearDown()

    def xid(self):
        if not getattr(self, '_xid', None):
            self._xid = xdo('search', '--name', 'PROBEEDIT').split()[-1]
        return self._xid

    def point(self, position):
        d = self.dialog
        grid = d._image_area._grid
        cell = [c for c in grid._each_cell() if c.position == position and c.get_mapped()][0]
        ok, pt = cell.compute_point(d, Graphene.Point().init(cell.get_width() / 2, cell.get_height() / 2))
        dx, dy = d.get_surface_transform()
        return int(pt.x + dx), int(pt.y + dy)

    def click(self, position, mod=None):
        x, y = self.point(position)
        xid = self.xid()
        xdo('mousemove', '--window', xid, x, y)
        settle(5)
        if mod:
            xdo('keydown', mod)
            settle(3)
        xdo('click', 1)
        settle(8)
        if mod:
            xdo('keyup', mod)
            settle(3)

    def key(self, name):
        xid = self.xid()
        xdo('windowfocus', '--sync', xid)
        settle(3)
        xdo('key', name)
        settle(10)

    def drag(self, source, target):
        x, y = self.point(source)
        tx, ty = self.point(target)
        xid = self.xid()
        xdo('mousemove', '--window', xid, x, y)
        settle(5)
        xdo('mousedown', 1)
        settle(5)
        for i in range(1, 21):
            xdo('mousemove', '--window', xid, x + (tx - x) * i // 20, y + (ty - y) * i // 20)
            settle(4)
        settle(5)
        xdo('mouseup', 1)
        settle()

    def state(self, label):
        area = self.dialog._image_area
        names = [os.path.basename(p) for p in area.get_file_listing()]
        print(label, names, 'sel', area._grid.get_selected_positions(),
              'window picked', [os.path.basename(p) for p in self.window.selected_page_paths()])

    def test_sequence(self):
        d = self.dialog
        d._load_original_files()
        settle()
        area = d._image_area
        handler = self.window.filehandler
        pages = area.get_file_listing()
        wait_for(lambda: all(handler.file_is_available(p) for p in pages))
        settle()
        self.state('START')
        grid = area._grid
        real_move, real_end, real_files = grid._move_dragged, area._files_drag_ended, area._files_to_drag
        def move(a, b):
            r = real_move(a, b); print('MOVE_DRAGGED', a, b, r); return r
        def end(m, r):
            print('DRAG_ENDED moved', m, 'reordered', r, 'dragged', len(area._dragged)); real_end(m, r)
        def files(pos):
            r = real_files(pos); print('FILES_TO_DRAG', pos, [os.path.basename(x) for x in r]); return r
        grid._move_dragged = move
        grid.files_drag_ended = end
        grid.files_to_drag = files
        mode = os.environ.get('PROBE_MODE', 'shift')
        self.click(0)
        self.click(1, 'shift')
        self.state('SELECTED FIRST')
        self.key('Delete')
        self.state('AFTER REMOVE FIRST')
        n = len(area.get_file_listing())
        if os.environ.get('PROBE_SEL', '1') == '1':
            self.click(n - 2)
            self.click(n - 1, 'shift')
        self.state('SELECTED LAST')
        time.sleep(1)
        settle()
        self.drag(n - 1, 0)
        self.state('AFTER DRAG')
        n = len(area.get_file_listing())
        self.click(n - 2)
        self.click(n - 1, 'shift' if mode == 'shift' else 'ctrl')
        self.state('SELECTED NEW LAST')
        self.key('Delete')
        self.state('AFTER REMOVE LAST')
        print('MISSING FILES', [p for p in area.get_file_listing() if not os.path.exists(p)])
        target = self.book if os.environ.get('PROBE_OVER') else os.path.join(self.tmp_dir, 'saved.cbz')
        from PIL import Image
        import io
        d._pack_archive(target)
        settle(60)
        with zipfile.ZipFile(target) as z:
            print('SAVED', [(n, Image.open(io.BytesIO(z.read(n))).size[0] - 100) for n in z.namelist() if n.endswith('.png')])
        def num(p):
            try:
                return Image.open(p).size[0] - 100
            except Exception as e:
                return repr(e)[:40]
        files = self.window.imagehandler.get_image_files()
        print('WINDOW PAGES', [(os.path.basename(p), num(p)) for p in files])
        print('WINDOW PICKED', [(os.path.basename(p), num(p)) for p in self.window.selected_page_paths()])
        print('EDITOR OPEN', edit_dialog._dialog is not None)
