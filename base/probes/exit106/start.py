"""Start MComix on a library of a few books, focus a cover, close the window.

Usage: start.py <checkout> <close|quit>; the exit status is the process's own."""
import os, sys, faulthandler
faulthandler.enable()
tree, how = sys.argv[1:3]
sys.path.insert(0, tree)
import glob
import mcomix.run as run
from mcomix import preferences
preferences.read_preferences_file()
run.setup_dependencies()
run.make_directories()
from mcomix.library import backend
library = backend.LibraryBackend()
for path in sorted(glob.glob(tree + '/test/files/archives/*.zip'))[:4]:
    library.add_book(path)
library.close()
sys.argv = ['mcomix', '--new-window']
from gi.repository import GLib, Gtk
state = {}
def act():
    from mcomix import main
    window = main.main_window()
    focus = window.get_focus()
    print(type(window.get_display()).__name__, 'active', window.is_active(),
          'focus', type(focus).__name__, focus is not None and focus.get_name(), flush=True)
    if state.setdefault('n', 0) < 20 and (focus is None or not window.is_active()):
        state['n'] += 1
        return True
    window.close() if how == 'close' else window.close_program()
    return False
GLib.timeout_add(500, act)
run.run()
print('left the main loop', flush=True)
