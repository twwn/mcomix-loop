"""Time histogram.draw_histogram on a page-like sample, and hash its
output, so a rewrite can be compared with HEAD's copy.

Run from the checkout with PYTHONPATH=. under xvfb-run.  Argument: a
path to a histogram.py to load instead of the checkout's (optional).
"""
import hashlib
import importlib.util
import os
import sys
import time

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('GdkPixbuf', '2.0')
from gi.repository import GdkPixbuf  # noqa: E402

import PIL.Image  # noqa: E402
import random  # noqa: E402

from mcomix import image_tools  # noqa: E402


def load(path):
    spec = importlib.util.spec_from_file_location('hist_under_test', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


path = sys.argv[1] if len(sys.argv) > 1 else os.path.join('mcomix', 'histogram.py')
histogram = load(path)
rng = random.Random(7)
samples = []
for kind in range(4):
    im = PIL.Image.new('RGB', (200, 300), (255, 255, 255))
    px = im.load()
    for x in range(200):
        for y in range(300):
            if kind == 0:
                px[x, y] = (rng.randrange(256),) * 3
            elif kind == 1:
                px[x, y] = (rng.randrange(256), rng.randrange(256), rng.randrange(256))
            elif kind == 2 and rng.random() < 0.1:
                px[x, y] = (0, 0, 0)
            elif kind == 3:
                px[x, y] = (rng.randrange(64), 200, rng.randrange(128, 256))
    samples.append(image_tools.pil_to_pixbuf(im))

digest = hashlib.sha256()
for logarithmic in (False, True):
    for pixbuf in samples:
        out = histogram.draw_histogram(pixbuf, logarithmic=logarithmic)
        digest.update(out.get_pixels())
times = []
for _ in range(5):
    start = time.perf_counter()
    for pixbuf in samples:
        histogram.draw_histogram(pixbuf)
    times.append((time.perf_counter() - start) / len(samples) * 1000)
print('digest', digest.hexdigest()[:16])
print('ms per histogram, best of 5: %.2f' % min(times))
sys.stdout.flush()
os._exit(0)
