"""Profile duplicates.find() over test_library_duplicates' 2000 books alike
in nothing (run sealed, no display, PYTHONPATH=<REPO>; argument 'time' to
only time five runs)."""
import cProfile
import pstats
import random
import sys
import time

from PIL import Image, ImageOps

from mcomix.library import duplicates, fingerprint


def books():
    chance = random.Random(7)

    def picture():
        cells = Image.frombytes('L', (4, 6), chance.randbytes(24))
        return ImageOps.autocontrast(cells.resize(
            (fingerprint.PICTURE_SIDE, fingerprint.PICTURE_SIDE),
            Image.Resampling.BICUBIC)).tobytes()

    return {book: fingerprint.Fingerprint(book, 0, 4, tuple(
        fingerprint.Sample(chance.randbytes(8), picture())
        for _ in range(4))) for book in range(2000)}


def digest(book):
    return b'%d' % book


found = books()
if sys.argv[1:] == ['time']:
    times = []
    for _ in range(5):
        started = time.perf_counter()
        assert duplicates.find(found, digest) == []
        times.append(time.perf_counter() - started)
    print('find: best %.3f s, median %.3f s' % (min(times), sorted(times)[2]))
else:
    profile = cProfile.Profile()
    profile.enable()
    duplicates.find(found, digest)
    profile.disable()
    pstats.Stats(profile).sort_stats('tottime').print_stats(12)
