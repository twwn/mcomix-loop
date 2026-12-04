"""One side of a clipboard handed between two processes.

clipboard_side.py owner <file>   puts <file> on the clipboard as a
                                 Gdk.FileList and a texture, and waits
                                 (CLIP_TYPED=1: the texture offered as
                                 a GdkTexture, not its own class)
clipboard_side.py reader         reads both back and prints them
Run both under one Xvfb (clipboard_two_processes.sh).
"""
import sys
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
import os  # noqa: E402
from gi.repository import Gdk, Gio, GLib, GObject, Gtk  # noqa: E402

Gtk.init()
loop = GLib.MainLoop()
clipboard = Gdk.Display.get_default().get_clipboard()
if sys.argv[1] == 'owner':
    path = sys.argv[2]
    clipboard.set_content(Gdk.ContentProvider.new_union([
        Gdk.ContentProvider.new_for_value(Gdk.FileList.new_from_list(
            [Gio.File.new_for_path(path)])),
        Gdk.ContentProvider.new_for_value(
            GObject.Value(Gdk.Texture, Gdk.Texture.new_from_filename(path))
            if os.environ.get('CLIP_TYPED')
            else Gdk.Texture.new_from_filename(path)),
    ]))
    print('OWNED', flush=True)
    GLib.timeout_add_seconds(8, loop.quit)
    loop.run()
else:
    left = [2]

    def done():
        left[0] -= 1
        if not left[0]:
            loop.quit()

    def files(clipboard, result):
        try:
            value = clipboard.read_value_finish(result)
            print('FILES', [f.get_path() for f in value.get_files()],
                  flush=True)
        except GLib.Error as error:
            print('FILES failed', error.message, flush=True)
        done()

    def texture(clipboard, result):
        try:
            value = clipboard.read_texture_finish(result)
            print('TEXTURE', value.get_width(), value.get_height(),
                  flush=True)
        except GLib.Error as error:
            print('TEXTURE failed', error.message, flush=True)
        done()

    def read():
        formats = clipboard.get_formats()
        print('FORMATS', formats.to_string(), flush=True)
        print('HAS FileList', formats.contain_gtype(Gdk.FileList),
              'Texture', formats.contain_gtype(Gdk.Texture), flush=True)
        clipboard.read_value_async(Gdk.FileList, GLib.PRIORITY_DEFAULT,
                                   None, files)
        clipboard.read_texture_async(None, texture)
        return False

    GLib.timeout_add(500, read)
    GLib.timeout_add_seconds(6, loop.quit)
    loop.run()
print('END', sys.argv[1], flush=True)
