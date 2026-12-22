"""Holds a key two seconds in the Open dialog and counts the rows it passes.

Copy it under test/ as test_zz_keyrepeat.py, run it with -s, remove it. Under
Wayland wtype holds the key, and GTK makes the repeats; PROBE_VKBD=<the built
vkbd/vkbd.c> presses the real key code instead. Under X11 it is xdotool, and
Xvfb repeats. PROBE_BOOK=<a large archive> adds the two tests of one."""
import os, shutil, subprocess, time, unittest
from gi.repository import GLib
from . import pump, wait_for, get_testfile_path
from .test_file_chooser import FileChooserTest


class KeyRepeatProbe(FileChooserTest):
    def _held(self, source, grid=False, location=False, key='Down', natural=False, click=False, recent=False):
        folder = os.path.join(self.tmp_dir, 'many')
        os.mkdir(folder)
        ext = os.path.splitext(source)[1]
        for n in range(40):
            shutil.copy(source, os.path.join(folder, '%02d%s' % (n, ext)))
        browser = self.dialog.browser
        browser.set_current_folder(folder)
        self.assertTrue(wait_for(lambda: browser._sorted.get_n_items() == 40))
        if recent:
            from gi.repository import Gtk, Gio
            manager = Gtk.RecentManager(filename=os.path.join(self.tmp_dir, 'r.xbel'))
            for name in sorted(os.listdir(folder)):
                manager.add_item(Gio.File.new_for_path(os.path.join(folder, name)).get_uri())
            pump()
            browser.recent_manager = manager
            browser.show_recent()
            self.assertTrue(wait_for(lambda: not browser.is_loading()))
            print('PROBE recent items', browser._sorted.get_n_items())
        if grid:
            browser.show_grid(True)
        if location:
            browser.show_location()
        pump()
        sel = browser.listing.selection
        start = 0 if key in ('Down', 'Next') else 39
        if not natural:
            sel.select_item(start, True)
            browser.files.grab_focus()
        pump()
        ok, b = browser.files.compute_bounds(self.dialog)
        wayland = type(self.dialog.get_display()).__name__ == 'GdkWaylandDisplay'
        print('PROBE display', type(self.dialog.get_display()).__name__)
        if not wayland:
            out = subprocess.run(['xdotool', 'search', '--onlyvisible', '--name', self.dialog.get_title()], capture_output=True, text=True).stdout.split()
            xid = out[-1]
            subprocess.run(['xdotool', 'mousemove', '--window', xid, '5', '5'])
            subprocess.run(['xdotool', 'windowfocus', '--sync', xid])
        pump(seconds=0.3)
        if click:
            ok, b = browser.files.compute_bounds(self.dialog)
            # Over the third row or so.
            subprocess.run(['xdotool', 'mousemove', '--window', xid, str(int(b.get_x() + 100)), str(int(b.get_y() + 70))])
            pump(seconds=0.2)
            subprocess.run(['xdotool', 'click', '1'])
            pump(seconds=0.5)
        elif not natural:
            browser.files.grab_focus()
            if browser.files is browser.listing:
                browser.listing.focus_on(start)
        pump(seconds=0.3)
        def selected():
            return [i for i in range(40) if sel.is_selected(i)]
        before = selected()
        print('PROBE im', [type(c).__name__ for c, _h in browser._composers])
        if wayland:
            # The 300 ms let the compositor hand the window its new keyboard.
            hold = ['wtype', '-s', '300', '-P', key, '-s', '2000', '-p', key]
            if os.environ.get('PROBE_VKBD'):
                hold = [os.environ['PROBE_VKBD'], {'Down': '108', 'Up': '103', 'Next': '109'}[key], '2000']
            proc = subprocess.Popen(hold)
        else:
            subprocess.run(['xdotool', 'keydown', key])
        end = time.monotonic() + 2.4
        seen = []
        ctx = GLib.MainContext.default()
        while time.monotonic() < end:
            ctx.iteration(False)
            s = selected()
            if not seen or seen[-1] != s:
                seen.append(s)
        if wayland:
            proc.wait(5)
        else:
            subprocess.run(['xdotool', 'keyup', key])
        pump(seconds=0.3)
        print('PROBE %s grid=%s loc=%s key=%s before %s steps %d after %s focus %s' % (
            os.path.basename(source), grid, location, key, before, len(seen), selected(),
            type(self.dialog.get_focus()).__name__))

    def test_png_pagedown(self):
        self._held(get_testfile_path('images', 'blue.png'), key='Next')

    def test_png_list(self):
        self._held(get_testfile_path('images', 'blue.png'))

    def test_png_grid(self):
        self._held(get_testfile_path('images', 'blue.png'), grid=True)

    def test_png_location(self):
        self._held(get_testfile_path('images', 'blue.png'), location=True)

    def test_cbz_list(self):
        self._held(get_testfile_path('archives', 'double-pages-test.cbz'))

    def test_zip_list_up(self):
        self._held(get_testfile_path('archives', '01-ZIP-Normal.zip'), key='Up')

    def test_natural(self):
        self._held(get_testfile_path('archives', '01-ZIP-Normal.zip'), natural=True)

    def test_click(self):
        self._held(get_testfile_path('archives', '01-ZIP-Normal.zip'), click=True)

    def test_click_grid(self):
        self._held(get_testfile_path('images', 'blue.png'), click=True, grid=True)

    def test_recent(self):
        self._held(get_testfile_path('archives', '01-ZIP-Normal.zip'), recent=True)

    def test_recent_click(self):
        self._held(get_testfile_path('archives', '01-ZIP-Normal.zip'), recent=True, click=True)

    @unittest.skipUnless(os.environ.get('PROBE_BOOK'), 'PROBE_BOOK names no archive')
    def test_big(self):
        self._held(os.environ['PROBE_BOOK'])

    @unittest.skipUnless(os.environ.get('PROBE_BOOK'), 'PROBE_BOOK names no archive')
    def test_big_natural(self):
        self._held(os.environ['PROBE_BOOK'], natural=True)
