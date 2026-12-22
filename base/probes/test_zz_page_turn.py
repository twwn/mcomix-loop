# Copy into <tree>/test/test_zz_page_turn.py and run from the tree:
#   timeout -k 5 60 env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a \
#     python3 -m pytest test/test_zz_page_turn.py -q -p no:cacheprovider -s | grep -E "TURN|^ +[0-9]"
# Opens STATE/probes/big60.cbz (60 pages of 1200x1800 JPEG), waits until
# every page is extracted, then turns 30 pages one at a time, each
# drawn before the next, and prints the median wall time per turn and
# the top of a cProfile of the whole run by cumulative time.
# PROFILE=0 skips the profile (for timing alone). OPTS=a,b turns on
# options first: smartbg, enhance (brightness 1.1), rot90, double,
# thumbs (smart thumb bg), manual (manga mode), crop (crop borders, set
# before the book opens; LOOK lines count border_box() per thread). Delete
# afterwards.
import cProfile
import io
import os
import pwd
import pstats
import statistics
import time

from . import MComixTest, pump, wait_for

from mcomix import constants, icons, main

# Copied into the tree, this file cannot find the skill from where it is:
# BOOK, or big60.cbz where a personal or a project install keeps it.
BOOK = os.environ.get('BOOK') or next(
    (path for path in (
        os.path.join(pwd.getpwuid(os.getuid()).pw_dir,  # HOME is the test's own
                     '.claude/skills/mcomix-loop/state/probes/big60.cbz'),
        os.path.join(os.getcwd(), '.claude/skills/mcomix-loop/state/probes/big60.cbz'))
     if os.path.exists(path)), 'big60.cbz')


class PageTurn(MComixTest):

    def test_turn(self):
        for directory in (constants.CONFIG_DIR, constants.DATA_DIR,
                          constants.THUMBNAIL_PATH):
            os.makedirs(directory, exist_ok=True)
        icons.load_icons()
        if 'crop' in os.environ.get('OPTS', '').split(','):
            from mcomix.preferences import prefs as early_prefs
            early_prefs['crop borders'] = True
        window = main.MainWindow(open_path=BOOK)
        main.set_main_window(window)
        try:
            window.set_default_size(1280, 900)
            window.present()
            handler = window.imagehandler
            wait_for(lambda: handler.get_number_of_pages() == 60, seconds=20)
            wait_for(lambda: all(handler.page_is_available(n)
                                 for n in range(1, 61)), seconds=30)
            pump()
            from mcomix.preferences import prefs
            opts = os.environ.get('OPTS', '').split(',')
            if 'smartbg' in opts:
                prefs['smart bg'] = True
            if 'enhance' in opts:
                window.enhancer.brightness = 1.1
            if 'rot90' in opts:
                prefs['rotation'] = 90
            if 'double' in opts:
                window.actiongroup.get_action('double_page').set_active(True)
            if 'thumbs' in opts:
                prefs['smart thumb bg'] = True
            if 'manual' in opts:
                window.actiongroup.get_action('manga_mode').set_active(True)
            window.draw_image()
            pump()
            times = []
            profiling = os.environ.get('PROFILE', '1') == '1'
            profile = cProfile.Profile()
            if profiling:
                profile.enable()
            import threading
            from mcomix import image_tools as it_mod
            looks = []
            real_box = it_mod.border_box

            def timed_box(pixbuf):
                t0 = time.perf_counter()
                box = real_box(pixbuf)
                looks.append((threading.current_thread().name,
                              (time.perf_counter() - t0) * 1000))
                return box
            it_mod.border_box = timed_box
            for _ in range(30):
                start = time.perf_counter()
                window.flip_page(1)
                wait_for(lambda: handler.page_is_available(), seconds=5)
                pump()
                times.append(time.perf_counter() - start)
            if profiling:
                profile.disable()
            print('TURN median %.1f ms, max %.1f ms over %d turns'
                  % (statistics.median(times) * 1000, max(times) * 1000,
                     len(times)))
            by_thread = {}
            for name, ms in looks:
                by_thread.setdefault(name.split('-')[0], []).append(ms)
            for name, values in by_thread.items():
                print('LOOK', name, len(values), 'calls, over 1 ms:',
                      sum(v > 1 for v in values), 'total %.1f ms' % sum(values))
            if profiling:
                # pstats refuses a profiler that never ran, so with
                # PROFILE=0 there is nothing to print.
                out = io.StringIO()
                pstats.Stats(profile, stream=out).sort_stats(
                    'cumulative').print_stats('mcomix', 25)
                print(out.getvalue())
        finally:
            window.terminate_program()
            window.destroy()
            main.set_main_window(None)
            pump()
