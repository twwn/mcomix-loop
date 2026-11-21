import cProfile, io, os, pstats, sys, time
from . import MComixTest, pump, wait_for
from mcomix import constants, icons, main

BOOK = os.environ['BOOK']
PAGES = int(os.environ.get('PAGES', '200'))


class OpenTest(MComixTest):
    def test_open(self):
        for directory in (constants.CONFIG_DIR, constants.DATA_DIR, constants.THUMBNAIL_PATH):
            os.makedirs(directory, exist_ok=True)
        icons.load_icons()
        window = main.MainWindow()
        main.set_main_window(window)
        profiling = os.environ.get('PROFILE', '1') == '1'
        try:
            window.set_default_size(1280, 900)
            window.present()
            pump()
            handler = window.imagehandler
            if os.environ.get('NOREFRESH'):
                window.thumbnailsidebar._list.refresh = lambda: None
            profile = cProfile.Profile()
            if profiling:
                profile.enable()
            start = time.perf_counter()
            seen = []
            import threading
            def _noted(page):
                seen.append((page, time.perf_counter() - start, threading.current_thread().name))
            handler.page_available += _noted
            extracted = []
            def _ex(extractor, name):
                extracted.append((name, time.perf_counter() - start))
            window.filehandler._extractor.file_extracted += _ex
            window.filehandler.open_file(BOOK)
            wait_for(lambda: handler.get_number_of_pages() == PAGES, seconds=20)
            listed = time.perf_counter() - start
            if os.environ.get('EDITOR_OPEN'):
                from mcomix import edit_dialog
                edit_dialog.open_dialog(None, window)
                editor = edit_dialog._dialog
                print('EDITOR opened at %.1f ms, %d pages out then' % (
                    (time.perf_counter() - start) * 1000,
                    sum(handler.page_is_available(n) for n in range(1, PAGES + 1))))
            wait_for(lambda: handler.page_is_available(1), seconds=20)
            pump()
            first = time.perf_counter() - start
            wait_for(lambda: all(handler.page_is_available(n) for n in range(1, PAGES + 1)), seconds=40)
            every = time.perf_counter() - start
            view = window.thumbnailsidebar._list
            drawn = wait_for(lambda: view._bound and all(item.thumbnail is not None for item in view._bound), seconds=20)
            thumbs = time.perf_counter() - start
            print('THUMBS %s %d bound at %.1f ms' % (drawn, len(view._bound), thumbs * 1000))
            if profiling:
                profile.disable()
            print('WALL listed %.1f ms, first page %.1f ms, all pages %.1f ms'
                  % (listed * 1000, first * 1000, every * 1000))
            print('AVAIL', [(p, round(t * 1000), n) for p, t, n in seen[:4]], [(p, round(t * 1000)) for p, t, n in seen[-2:]])
            print('EXTR', [(n, round(t * 1000)) for n, t in extracted[:4]], [(n, round(t * 1000)) for n, t in extracted[-2:]])
            if profiling:
                out = io.StringIO()
                pstats.Stats(profile, stream=out).sort_stats('tottime').print_stats('mcomix', 25)
                print(out.getvalue())
            if os.environ.get('EDITOR_OPEN'):
                grid = editor._image_area._grid
                done = wait_for(lambda: grid._bound and all(item.thumbnail is not None for item in grid._bound), seconds=20)
                print('EDITOR thumbs %s %d bound at %.1f ms' % (done, len(grid._bound), (time.perf_counter() - start) * 1000))
                edit_dialog.close_dialog()
                pump()
        finally:
            window.filehandler.close_file()
            pump()
            window.destroy()
            pump()
            backend = sys.modules.get('mcomix.library.backend')
            if backend is not None and backend._backend is not None:
                backend._backend.close()
                backend._backend = None
