"""Slideshow running; the delete prompt goes up over the book; does the
show go on behind it, as far as into another book?"""
import os, shutil, sys, unittest, unittest.mock
from gi.repository import Gtk
from test import MComixTest, NORMAL_ZIP, pump, wait_for
from mcomix import tools
from mcomix.preferences import prefs


class Probe(MComixTest):
    def test_it(self):
        self.prepare_main_window()
        folder = os.path.join(self.tmp_dir, 'books')
        os.makedirs(folder)
        paths = [os.path.join(folder, n) for n in ('a.zip', 'b.zip', 'c.zip')]
        for p in paths:
            shutil.copy(NORMAL_ZIP, p)
        prefs['slideshow delay'] = 100
        self.open_main_window(open_path=paths[0])
        self.wait_for_pages()
        fh = self.window.filehandler
        print('pages', self.window.imagehandler.get_number_of_pages())
        self.window.file_actions.swap_pages(1, 2); self.window.slideshow._start()
        with unittest.mock.patch.object(tools, 'trash_refuses', lambda p: False):
            pump()
            pump()
            prompts = [w for w in Gtk.Window.list_toplevels()
                       if type(w).__name__ == 'MessageDialog' and w.get_visible()]
            print('prompts', len(prompts), 'modal', [p.get_modal() for p in prompts])
            print('on show', len([w for w in Gtk.Window.list_toplevels() if type(w).__name__ == 'MessageDialog' and w.get_visible()])); print('before: %s page %d' % (os.path.basename(fh.get_path_to_base()),
                  self.window.imagehandler.get_current_page()))
            wait_for(lambda: False, seconds=3)
            print('prompts after 3 s:', len([w for w in Gtk.Window.list_toplevels() if type(w).__name__ == 'MessageDialog' and w.get_visible()])); print('after 3 s: %s page %d' % (
                os.path.basename(fh.get_path_to_base()),
                self.window.imagehandler.get_current_page()))
        self.window.slideshow._stop()
        for w in Gtk.Window.list_toplevels():
            if w is not self.window and w.get_visible():
                w.destroy()
        self.close_main_window()


if __name__ == '__main__':
    import atexit
    unittest.main(argv=[sys.argv[0], 'Probe'], exit=False)
    sys.stdout.flush()
    atexit._run_exitfuncs()
    os._exit(0)
