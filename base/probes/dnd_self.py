"""A drag inside one ThumbnailGridView, for which action X11 settles on.

PYTHONPATH=<REPO> dnd_self.py <file> <source actions> <cell target actions>
with actions as names joined by '|', such as COPY|MOVE.  Prints MOVED
when a cell took the drag as a reordering and END with the drag's
selected action at its end.
"""
import subprocess
import sys
import time
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk  # noqa: E402
from mcomix import thumbnail_list  # noqa: E402


def actions(names):
    value = Gdk.DragAction(0)
    for name in names.split('|'):
        value |= getattr(Gdk.DragAction, name)
    return value


path, source_actions, target_actions = sys.argv[1:4]
window = Gtk.Window(title='mcomix-dnd-self')
window.set_default_size(400, 300)
grid = thumbnail_list.ThumbnailGridView()
grid.generate_thumbnail = lambda uid: GdkPixbuf.Pixbuf.new(
    GdkPixbuf.Colorspace.RGB, False, 8, 48, 48)
grid.set_thumbnail_size(48)
grid.files_to_drag = lambda position: [path]
grid._move_dragged = lambda s, d: print('MOVED', s, d, flush=True) or True
original = grid._add_reorder_controllers


def controllers(cell):
    source = original(cell)
    if source is not None:
        source.set_actions(actions(source_actions))
        source.connect('drag-end', lambda s, drag, delete: print(
            'END', drag.get_selected_action(), 'delete', delete,
            flush=True))
        for controller in list(cell.observe_controllers()):
            if isinstance(controller, Gtk.DropTarget):
                controller.set_actions(actions(target_actions))
    return source


grid._add_reorder_controllers = controllers
grid._decorate_cell = lambda cell: controllers(cell)
grid.set_reorderable(True)
grid.set_items(thumbnail_list.ThumbnailItem('p%d' % i, tooltip='p%d' % i)
               for i in range(4))
window.set_child(grid)
window.present()
context = GLib.MainContext.default()
deadline = time.monotonic() + 3
while time.monotonic() < deadline:
    context.iteration(False)
    time.sleep(0.01)
xid = subprocess.run(['xdotool', 'search', '--name', 'mcomix-dnd-self'],
                     capture_output=True, text=True).stdout.split()[-1]
subprocess.run(['xdotool', 'windowmove', xid, '0', '0'])
for i in range(30):
    context.iteration(False)
    time.sleep(0.01)
cells = []
widget = grid.get_first_child()
while widget is not None:
    child = widget.get_first_child()
    if isinstance(child, thumbnail_list._ThumbnailCell):
        cells.append(child)
    widget = widget.get_next_sibling()
dx, dy = window.get_surface_transform()
points = []
for cell in cells[:3]:
    ok, bounds = cell.compute_bounds(window)
    points.append((int(dx + bounds.get_x() + bounds.get_width() / 2),
                   int(dy + bounds.get_y() + bounds.get_height() / 2)))
print('CELLS', points, flush=True)
(x0, y0), (x2, y2) = points[0], points[2]
steps = [['mousemove', str(x0), str(y0)], ['mousedown', '1']]
for k in range(1, 9):
    steps.append(['mousemove', str(x0 + (x2 - x0) * k // 8),
                  str(y0 + (y2 - y0) * k // 8)])
steps.append(['mouseup', '1'])
for step in steps:
    subprocess.run(['xdotool'] + step)
    end = time.monotonic() + 0.15
    while time.monotonic() < end:
        context.iteration(False)
        time.sleep(0.01)
end = time.monotonic() + 1
while time.monotonic() < end:
    context.iteration(False)
    time.sleep(0.01)
print('DONE', flush=True)
import atexit  # noqa: E402
atexit._run_exitfuncs()
import os  # noqa: E402
os._exit(0)
