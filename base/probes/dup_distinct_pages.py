"""Pairs of distinct drawn pages (on white and edge to edge) that
duplicates._same_page() takes for the same, at any turn."""
import os
import sys
import time

sys.path.insert(0, os.getcwd())
sys.argv = ['x']
import importlib.util  # noqa: E402
spec = importlib.util.spec_from_file_location(
    'crop_probe_lib', os.path.join(os.path.dirname(__file__),
                                   'crop_probe.py'))
from test import drawn_page  # noqa: E402
from mcomix.library import duplicates, fingerprint  # noqa: E402
import io  # noqa: E402
import random  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def edge_to_edge(seed, size=(600, 900)):
    chance = random.Random(seed)
    page = Image.new('RGB', size, tuple(chance.randrange(256)
                                        for _ in range(3)))
    draw = ImageDraw.Draw(page)
    width, height = size
    for _ in range(30):
        left, top = chance.randrange(-50, width), chance.randrange(-50, height)
        box = (left, top, left + chance.randrange(40, width // 2),
               top + chance.randrange(40, height // 2))
        colour = tuple(chance.randrange(256) for _ in range(3))
        (draw.rectangle if chance.random() < 0.5 else draw.ellipse)(
            box, fill=colour, outline='black', width=3)
    return page


def sample(image):
    data = io.BytesIO()
    image.save(data, 'PNG')
    return duplicates._page(fingerprint.Sample(
        os.urandom(8), fingerprint.picture_of(io.BytesIO(data.getvalue()))[0]))


pages = [sample(drawn_page(seed).convert('RGB')) for seed in range(150)]
pages += [sample(edge_to_edge(seed)) for seed in range(1000, 1150)]
started = time.perf_counter()
same = moved = 0
for i, page in enumerate(pages):
    for other in pages[i + 1:]:
        for turn in range(8):
            if duplicates._same_page(page, other, turn):
                same += 1
                print('same', i, turn)
print('%d pages, %d pairs x 8 turns: %d same; %.1f s' % (
    len(pages), len(pages) * (len(pages) - 1) // 2, same,
    time.perf_counter() - started))
sys.stdout.flush()
import atexit  # noqa: E402
atexit._run_exitfuncs()
os._exit(0)
