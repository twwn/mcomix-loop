"""One side of a two-process drag: side.py sender|receiver <file>."""
import sys
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
from gi.repository import GdkPixbuf, GLib, Gtk  # noqa: E402
from mcomix import thumbnail_list  # noqa: E402

role, path = sys.argv[1], sys.argv[2]
loop = GLib.MainLoop()
window = Gtk.Window(title='mcomix-dnd-' + role)
window.set_default_size(300, 300)
grid = thumbnail_list.ThumbnailGridView()
grid.generate_thumbnail = lambda uid: GdkPixbuf.Pixbuf.new(
    GdkPixbuf.Colorspace.RGB, False, 8, 48, 48)
grid.set_thumbnail_size(48)
if role == 'sender':
    grid.files_to_drag = lambda position: [path]
    grid.files_drag_ended = lambda moved, reordered: print(
        'ENDED moved', moved, 'reordered', reordered, flush=True)
else:
    def dropped(paths, position):
        print('DROPPED', paths, position, flush=True)
        GLib.timeout_add(200, loop.quit)
        return True
    grid.accept_dropped_files(dropped)
    moved = []
    grid._move_dragged = lambda s, d: moved.append((s, d)) or print('MOVED', s, d, flush=True) or True
grid.set_reorderable(True)
grid.set_items(thumbnail_list.ThumbnailItem('p%d' % i, tooltip='p%d' % i)
               for i in range(4))
scroller = Gtk.ScrolledWindow()
scroller.set_child(grid)
window.set_child(scroller)
window.connect('close-request', lambda *a: loop.quit() or False)
window.present()
GLib.timeout_add_seconds(25, loop.quit)
loop.run()
print('END', role, flush=True)
import os  # noqa: E402
os._exit(0)
