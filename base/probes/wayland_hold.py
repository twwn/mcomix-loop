"""A still press-and-hold on a page of the archive editor's grid, then a
drag, on a Wayland compositor (cage) with vptr.py: the flags of the page's
cell, the grid's focus and the window's, and the colour drawn beside the
picture, printed when they change.  Copy under test/ as test_zz_hold.py;
PROBES names the folder vptr.py lies in, OUT one for the screenshots."""
import os
import subprocess
import time
import zipfile

import gi
gi.require_version('Gdk', '4.0')
from gi.repository import GLib, Graphene, Gtk  # noqa: E402

from . import MComixTest, closing_offers, closing_prompts  # noqa: E402


def settle(n=25):
    context = GLib.MainContext.default()
    for _ in range(n):
        while context.pending():
            context.iteration(False)
        time.sleep(0.02)


def wait_until(predicate, seconds=10):
    deadline = time.monotonic() + seconds
    while not predicate() and time.monotonic() < deadline:
        settle(5)
    return predicate()


FLAGS = {'ACTIVE': Gtk.StateFlags.ACTIVE, 'BACKDROP': Gtk.StateFlags.BACKDROP, 'PRELIGHT': Gtk.StateFlags.PRELIGHT,
         'SELECTED': Gtk.StateFlags.SELECTED,
         'FOCUSED': Gtk.StateFlags.FOCUSED,
         'FOCUS_WITHIN': Gtk.StateFlags.FOCUS_WITHIN,
         'FOCUS_VISIBLE': Gtk.StateFlags.FOCUS_VISIBLE}


class HoldProbe(MComixTest):

    def setUp(self):
        super().setUp()
        from PIL import Image
        book = os.path.join(self.tmp_dir, 'long.cbz')
        with zipfile.ZipFile(book, 'w') as z:
            for i in range(1, 13):
                name = os.path.join(self.tmp_dir, 'l%02d.png' % i)
                Image.new('RGB', (40, 60), (i * 6 % 256, 80, 160)).save(name)
                z.write(name, 'p%02d.png' % i)
        self.prepare_main_window()
        self.open_main_window(open_path=book)
        self.wait_for_pages()
        self.panel = self.window.show_editor()
        self.panel.fetch()
        self.window.present()
        wait_until(lambda: self.window.get_surface() is not None
                   and self.window.get_mapped())
        wait_until(lambda: len([c for c in self.grid()._each_cell()
                                if c.get_mapped()]) >= 4)
        # A headless seat has no keyboard, and a window without one is
        # never active: wtype adds one for as long as it waits.
        self.keyboard = subprocess.Popen(['wtype', '-s', '40000', '-k', 'Shift_L'])
        wait_until(self.window.is_active)
        settle(40)

    def tearDown(self):
        self.keyboard.kill()
        self.keyboard.wait()
        self.window.hide_editor()
        for prompt in closing_prompts() + closing_offers():
            prompt.destroy()
        settle(10)
        self.close_main_window()
        super().tearDown()

    def grid(self):
        return self.panel._image_area._grid

    def cell(self, position):
        for cell in self.grid()._each_cell():
            if cell.get_mapped() and cell.position == position:
                return cell
        raise AssertionError('no mapped cell at %d' % position)

    def state(self, cell):
        parent = cell.get_parent()
        flags = parent.get_state_flags() if parent else 0
        names = [n for n, f in FLAGS.items() if flags & f]
        focus = self.window.get_focus()
        return ('grid_focus=%s active=%s focus=%s cell=%s'
                % (self.grid().has_focus(), self.window.is_active(),
                   type(focus).__name__, ','.join(names)))

    def point(self, cell):
        ok, point = cell.compute_point(self.window, Graphene.Point().init(
            cell.get_width() / 2, cell.get_height() / 2))
        assert ok
        sx, sy = self.window.get_surface_transform()
        return int(point.x + sx), int(point.y + sy)

    def names(self):
        return [i.label
                for i in self.grid().each_item()]

    def hold(self, label, cell, *more, held=3.0):
        x, y = self.point(cell)
        log = open(os.path.join(os.environ['OUT'], label + '.vptr'), 'w+')
        start = time.monotonic()
        pointer = subprocess.Popen(
            ['python3', os.path.join(os.environ['PROBES'], 'vptr.py'), str(x), str(y),
             '1', '--hold', str(held), *map(str, more)], stderr=log)
        last, shots = None, 0
        while pointer.poll() is None:
            settle(2)
            now = self.state(cell)
            if now != last:
                shot = os.path.join(os.environ['OUT'], '%s-%d.png' % (label, shots))
                shots += 1
                subprocess.run(['grim', shot], check=False)
                print('HOLD %s t=%.2f %s' % (label, time.monotonic(), now), flush=True)
                last = now
        settle(20)
        log.seek(0)
        print('HOLD %s %s after: %s' % (label, log.read().replace(chr(10), ' | '), self.state(cell)), flush=True)

    def test_hold(self):
        print('HOLD backend', type(self.window.get_display()).__name__, flush=True)
        self.hold('unselected', self.cell(1))
        self.hold('selected', self.cell(1))

    def test_hold_then_drag(self):
        print('HOLD order before', self.names(), flush=True)
        self.hold('drag', self.cell(1), '--to', *self.point(self.cell(3)), held=1.5)
        print('HOLD order after ', self.names(), flush=True)

    def test_picked_then_drag(self):
        self.hold('pick', self.cell(1), held=0.1)
        self.hold('picked', self.cell(1), '--to', *self.point(self.cell(3)), held=1.5)
        print('HOLD order after ', self.names(), flush=True)
