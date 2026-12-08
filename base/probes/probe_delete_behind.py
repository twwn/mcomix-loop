"""Delete prompt up for book A; another book is opened behind it (what a
handover from a second MComix does); the prompt is answered Move to Trash."""
import os, shutil, sys, unittest, unittest.mock
from gi.repository import Gtk
from test import MComixTest, NORMAL_ZIP, pump, wait_for
from mcomix import tools
from mcomix.dialog import Response


class Probe(MComixTest):
    def test_it(self):
        self.prepare_main_window()
        folder = os.path.join(self.tmp_dir, 'books')
        os.makedirs(folder)
        paths = [os.path.join(folder, n) for n in ('a.zip', 'b.zip', 'c.zip')]
        for p in paths:
            shutil.copy(NORMAL_ZIP, p)
        self.open_main_window(open_path=paths[0])
        self.wait_for_pages()
        fh = self.window.filehandler
        with unittest.mock.patch.object(tools, 'move_to_trash', os.remove), \
                unittest.mock.patch.object(tools, 'trash_refuses', lambda p: False):
            self.window.file_actions.delete()
            pump()
            prompts = [w for w in Gtk.Window.list_toplevels()
                       if type(w).__name__ == 'MessageDialog' and w.get_visible()]
            print('prompts', len(prompts))
            fh.open_file(paths[2])
            wait_for(lambda: fh.get_path_to_base() == paths[2])
            print('open before answer:', os.path.basename(fh.get_path_to_base()))
            prompts[0].emit('response', Response.OK)
            pump(); pump()
            wait_for(lambda: False, seconds=1.5)
            print('a.zip exists:', os.path.exists(paths[0]))
            print('open after answer:', os.path.basename(fh.get_path_to_base() or '-'))
        for w in Gtk.Window.list_toplevels():
            if w is not self.window and w.get_visible():
                w.destroy()
        self.close_main_window()


if __name__ == '__main__':
    import atexit
    r = unittest.main(argv=[sys.argv[0], 'Probe'], exit=False)
    sys.stdout.flush()
    atexit._run_exitfuncs()
    os._exit(0)
