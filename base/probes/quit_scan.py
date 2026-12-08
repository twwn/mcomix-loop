"""Quit MComix while the library's scan of a slow watched folder runs:
how long does terminate_program() take?  Run from a checkout with
PYTHONPATH=$PWD, sealed, under xvfb."""
import sys, time, threading, unittest, atexit, os
from unittest import mock
from test import test_library_dialog as t
from mcomix.library import backend_types

SLOW = 4.0


class Probe(t._LibraryWindowTest):
    def test_quit_during_scan(self):
        dialog = self._open()
        self._watching(dialog)
        started = threading.Event()

        def slow(entry, known):
            started.set()
            time.sleep(SLOW)
            return []
        with mock.patch.object(backend_types._WatchListEntry,
                               'get_new_files', slow):
            dialog.scan_for_new_files()
            assert started.wait(5)
            t0 = time.monotonic()
            self.window.terminate_program()
            took = time.monotonic() - t0
        print('terminate_program took %.2f s with a %.1f s scan'
              % (took, SLOW))
        sys.stdout.flush()


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0], 'Probe'], exit=False)
    sys.stdout.flush()
    atexit._run_exitfuncs()
    os._exit(0)
