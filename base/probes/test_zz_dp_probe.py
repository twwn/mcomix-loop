"""Probe: double page mode, every turn from every view, for several layouts."""
import os
import shutil

from . import MainWindowLaterTest, get_testfile_path, pump, wait_for
from mcomix import constants, page_marks
from mcomix.preferences import prefs

_PAGES = {'N': get_testfile_path('images', 'portrait-no-exif.png'),
          'W': get_testfile_path('images', 'landscape-no-exif.png')}
LAYOUTS = os.environ.get('DP_LAYOUTS', 'WNNNW NNNNW WNNNN NWNNW NNWNN WNNW NNNN NNNNN NNNNNN WNWNW NNWWNN NWNNNW NNWNNN').split()
T, WIDE = constants.SHOW_DOUBLE_AS_ONE_TITLE, constants.SHOW_DOUBLE_AS_ONE_WIDE
OPTS = {'t+w': T | WIDE, 'w': WIDE, 't': T, '-': 0}


class Probe(MainWindowLaterTest):

    def _open(self, layout):
        prefs['default double page'] = True
        folder = os.path.join(self.tmp_dir, layout)
        os.mkdir(folder)
        for number, kind in enumerate(layout, 1):
            shutil.copy(_PAGES[kind], os.path.join(folder, '%02d.png' % number))
        self.open_main_window(open_path=os.path.join(folder, '01.png'))
        h = self.window.imagehandler
        self.assertTrue(wait_for(lambda: h.get_number_of_pages() == len(layout), seconds=20))
        self.assertTrue(wait_for(lambda: all(h.page_is_available(p) for p in range(1, len(layout) + 1)), seconds=20))
        pump()

    def _shown(self):
        page = self.window.imagehandler.get_current_page()
        return '%d+%d' % (page, page + 1) if self.window.displayed_double() else str(page)

    def _go(self, page):
        self.window.set_page(page)
        pump()

    def _turn(self, step, single=False):
        self.window.flip_page(step, single_step=single)
        pump()
        return self._shown()

    def _probe(self, layout):
        self._open(layout)
        n = len(layout)
        for spec in os.environ.get('DP_MARKS', '').split(','):
            if spec:
                kind, page = spec[0], int(spec[1:])
                page_marks.mark(*self.window.filehandler.page_identity(page), page_marks.ALONE if kind == 'a' else page_marks.SKIP, True)
        if os.environ.get('DP_MANGA'):
            self.window.change_manga_mode(True) if hasattr(self.window, 'change_manga_mode') else None
        self.window.next_book = lambda *a: None
        self.window.previous_book = lambda *a: None
        for name, opt in OPTS.items():
            prefs['virtual double page for fitting images'] = opt
            self._go(1 if n > 1 else 1)
            self._go(2); self._go(1)
            fwd = [self._shown()]
            while self.window.imagehandler.get_current_page() + self.window.displayed_double() < n:
                fwd.append(self._turn(+1))
            back = []
            while self.window.imagehandler.get_current_page() > 1:
                back.append(self._turn(-1))
            self._go(2); self._go(1)
            self.window.last_page(); pump()
            end = self._shown()
            out = {}
            for single in (True, False):
                moves = []
                for page in range(1, n + 1):
                    for step in (-1, +1):
                        self._go(page)
                        if page == 1:
                            self._go(2); self._go(1)
                        before = self._shown()
                        b = [int(x) for x in before.split('+')]
                        if (step < 0 and b[0] == 1) or (step > 0 and b[-1] == n):
                            continue
                        after = self._turn(step, single=single)
                        a = [int(x) for x in after.split('+')]
                        flag = ''
                        if set(a) <= set(b):
                            flag = '!NONEW'
                        elif not single and set(a) & set(b):
                            flag = '!OVERLAP'
                        lo, hi = (a[-1], b[0]) if step < 0 else (b[-1], a[0])
                        if hi - lo > 1:
                            flag += '!GAP'
                        moves.append('%s%s%s%s' % (before, '<' if step < 0 else '>', after, flag))
                out[single] = sorted(set(moves), key=moves.index)
            print('PROBE %-7s %-3s End=%s%s  fwd: %s  back: %s\n   single: %s\n   double: %s' % (
                layout, name, end, '' if end == fwd[-1] else '!END', ' '.join(fwd), ' '.join(back),
                ' '.join(out[True]), ' '.join(out[False])), flush=True)


for _layout in LAYOUTS:
    setattr(Probe, 'test_' + _layout, lambda self, layout=_layout: self._probe(layout))
