# Enhance card open, brightness slider moved STEPS times at 30 ms intervals, as a drag does.
# Env: PAGES, W, H, PREFS="name=value;..".  Run from the checkout through run.sh.
import io, os, random, statistics, sys, time, unittest, zipfile
from test import MComixTest, pump, wait_for
from PIL import Image
from mcomix import constants, icons, main, enhance_panel, thumbbar, enhance_backend
from mcomix.preferences import prefs
from gi.repository import GLib

PAGES = int(os.environ.get('PAGES', '200'))
W, H = int(os.environ.get('W', '1600')), int(os.environ.get('H', '2400'))


def find(widget, cls):
    if isinstance(widget, cls):
        return widget
    child = widget.get_first_child()
    while child is not None:
        got = find(child, cls)
        if got is not None:
            return got
        child = child.get_next_sibling()


class Probe(MComixTest):
    def test(self):
        for d in (constants.CONFIG_DIR, constants.DATA_DIR, constants.THUMBNAIL_PATH):
            os.makedirs(d, exist_ok=True)
        icons.load_icons()
        datas = []
        for n in range(8):
            noise = Image.effect_noise((W // 4, H // 4), 40 + n).resize((W, H), Image.BILINEAR).convert('RGB')
            buf = io.BytesIO()
            noise.save(buf, 'JPEG', quality=85)
            datas.append(buf.getvalue())
        book = os.path.join(self.tmp_dir, 'b.cbz')
        with zipfile.ZipFile(book, 'w') as z:
            for i in range(PAGES):
                z.writestr('page %05d.jpg' % i, datas[i % 8])
        for k, v in (kv.split('=') for kv in os.environ.get('PREFS', '').split(';') if kv):
            prefs[k] = eval(v)
        if os.environ.get('GATE'):
            real_load = thumbbar.ThumbnailSidebar.load_thumbnails

            def gated(self):
                if self.get_visible():
                    real_load(self)
            thumbbar.ThumbnailSidebar.load_thumbnails = gated
        window = main.MainWindow(open_path=book)
        main.set_main_window(window)
        try:
            window.set_default_size(1280, 900)
            window.present()
            handler = window.imagehandler
            wait_for(lambda: handler.get_number_of_pages() == PAGES and handler.page_is_available(PAGES), seconds=60)

            def idle(seconds):
                t = time.perf_counter()
                while time.perf_counter() - t < seconds:
                    pump()
                    time.sleep(0.002)
            idle(3)
            window.actiongroup.get_action('enhance_image').set_active(True)
            idle(2)
            panel = find(window, enhance_panel.EnhancePanel)
            scale = panel._brightness_scale
            if os.environ.get('NOBAR'):
                # upper bound: the sidebar keeps its thumbnails through the drag
                window.thumbnailsidebar.clear = lambda: None
            if os.environ.get('CACHE'):
                real_fit, kept = enhance_panel.image_tools, {}

                class Kept:
                    def __getattr__(self, name):
                        return getattr(real_fit, name)

                    def fit_in_rectangle(self, src, *a, **k):
                        if src not in kept:
                            kept.clear()
                            kept[src] = real_fit.fit_in_rectangle(src, *a, **k)
                        return kept[src]
                enhance_panel.image_tools = Kept()

            spent = {}
            by = {}

            def wrap(owner, name):
                real = getattr(owner, name)

                def timed(*a, **k):
                    t = time.perf_counter()
                    import threading, sys as s_
                    if name == 'enhanced':
                        key = 'from ' + s_._getframe(2).f_code.co_name + ' on ' + threading.current_thread().name.split('-')[0]
                        by[key] = by.get(key, 0) + 1
                    try:
                        return real(*a, **k)
                    finally:
                        spent.setdefault(name, []).append((time.perf_counter() - t) * 1000)
                setattr(owner, name, timed)
            wrap(window.thumbnailsidebar, 'clear')
            wrap(window.thumbnailsidebar, 'load_thumbnails')
            wrap(window, 'load_library_covers')
            wrap(panel, 'draw_histogram')
            wrap(window.thumbnailsidebar._list, 'clear')
            wrap(window.thumbnailsidebar._list.store, 'remove_all')
            wrap(window.thumbnailsidebar._list, 'stop_update')
            wrap(window.imagehandler, 'get_shown_pixbufs')
            wrap(window.enhancer, 'enhanced')
            wrap(window, 'draw_image')
            from mcomix import image_tools
            wrap(image_tools, 'fit_in_rectangle')
            beats = [time.perf_counter()]
            gaps = []

            def beat():
                now = time.perf_counter()
                gaps.append((now - beats[0]) * 1000)
                beats[0] = now
                return True
            GLib.timeout_add(5, beat, priority=GLib.PRIORITY_HIGH)
            idle(0.2)
            gaps.clear()
            # A real main loop, the slider moved by a 30 ms timer at the
            # priority of an input event, as a drag moves it.
            steps = int(os.environ.get('STEPS', '20'))
            times, fired, shown, waits = [], [], [], []
            pending = []
            real_draw = window._draw_image

            def draw(*a, **k):
                out = real_draw(*a, **k)
                shown.append(1)
                return out
            window._draw_image = draw
            loop = GLib.MainLoop()
            clock = window.get_frame_clock()

            def painted(*a):
                if pending and shown:
                    now = time.perf_counter()
                    waits.extend((now - t) * 1000 for t in pending)
                    pending.clear()
                    shown.clear()
                    if len(times) == steps:
                        loop.quit()
            clock.connect('after-paint', painted)

            def step():
                t = time.perf_counter()
                pending.append(t)
                scale.set_value(0.02 * (len(times) + 1))
                times.append((time.perf_counter() - t) * 1000)
                fired.append(t)
                return len(times) < steps
            start = time.perf_counter()
            GLib.timeout_add(int(os.environ.get('GAP', '30')), step)
            GLib.timeout_add_seconds(40, loop.quit)
            loop.run()
            total = (time.perf_counter() - start) * 1000
            print('step call: median %.1f ms, max %.1f ms; %d steps (due 30 ms apart) until the last was painted: %.0f ms' % (statistics.median(times), max(times), len(times), total))
            print('step to painted page: median %.0f ms, max %.0f ms; frames with a redraw %d' % (statistics.median(waits), max(waits), len(set(waits))))
            gaps.sort(reverse=True)
            print('main loop stalls, worst: %s' % ' '.join('%.0f' % g for g in gaps[:5]))
            import collections, threading
            sb = window.thumbnailsidebar
            print('  sidebar visible=%s mapped=%s bound=%d rows=%d' % (sb.get_visible(), sb.get_mapped(), len(sb._list._bound), sb._list.store.get_n_items()))
            print('  enhanced by caller:', by)
            for name, v in spent.items():
                print('  %s: %d calls, median %.1f ms, max %.1f ms' % (name, len(v), statistics.median(v), max(v)))
        finally:
            window.terminate_program()
            window.destroy()
            main.set_main_window(None)
            pump()


unittest.main(argv=[sys.argv[0]], exit=False)
sys.stdout.flush()
import atexit
atexit._run_exitfuncs()
os._exit(0)
