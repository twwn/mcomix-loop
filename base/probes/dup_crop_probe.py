"""Prototype: a page comparison that forgives another crop, a cut side and
a scanner's tag.  Prints, for altered copies of two kinds of cover (drawn
on white, drawn edge to edge), the plain difference, the coarse-hash
parts shared, and the best difference over crops; then the same over
all pairs of distinct pages.  Run from the checkout, sealed."""
import io
import os
import random
import sys
import time

sys.path.insert(0, os.getcwd())
from PIL import Image, ImageDraw, ImageOps  # noqa: E402
from test import drawn_page  # noqa: E402
from mcomix.library import duplicates, fingerprint  # noqa: E402

SIDE = fingerprint.PICTURE_SIDE
STEP = 0.025
REACH = 0.1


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


def picture(image, format='PNG', **options):
    data = io.BytesIO()
    image.save(data, format, **options)
    data.seek(0)
    return fingerprint.picture_of(data)[0]


def cropped(image, left, top, right, bottom):
    """<image> as a 16-pixel picture with the shares of its sides cut."""
    if not (left or top or right or bottom):
        return image
    box = (left * SIDE, top * SIDE, (1 - right) * SIDE, (1 - bottom) * SIDE)
    return image.transform((SIDE, SIDE), Image.Transform.EXTENT, box,
                           Image.Resampling.BILINEAR)


NORM = os.environ.get('NORM') == '1'


def levelled(levels):
    if not NORM:
        return levels
    count = len(levels)
    mean = sum(levels) / count
    spread = (sum((v - mean) ** 2 for v in levels) / count) ** 0.5 or 1
    return [128 + (v - mean) * 50 / spread for v in levels]


def gap(one, other, sides, trim):
    """The difference with <sides> moved: a positive share cuts the
    other's side, a negative one this one's."""
    mine = levelled(cropped(one, *(max(0, -s) for s in sides)).tobytes())
    its = levelled(cropped(other, *(max(0, s) for s in sides)).tobytes())
    diffs = sorted(abs(a - b) for a, b in zip(mine, its))
    if trim:
        diffs = diffs[:len(diffs) - len(diffs) * trim // 100]
    return sum(diffs) / len(diffs)


def tolerant(one, other, trim=0):
    """The least difference over crops, by coordinate descent."""
    one = Image.frombytes('L', (SIDE, SIDE), one)
    other = Image.frombytes('L', (SIDE, SIDE), other)
    sides = [0.0] * 4
    best = gap(one, other, sides, trim)
    tries = 1
    while True:
        moves = []
        for side in range(4):
            for step in (STEP, -STEP):
                moved = list(sides)
                moved[side] += step
                if abs(moved[side]) <= REACH + 1e-9:
                    moves.append(moved)
        scored = [(gap(one, other, m, trim), m) for m in moves]
        tries += len(scored)
        found, moved = min(scored)
        if found >= best:
            return best, tries
        best, sides = found, moved


LOOKUPS = [(0, 0, 0, 0), (.05, .05, .05, .05), (.08, 0, 0, 0),
           (0, .08, 0, 0), (0, 0, .08, 0), (0, 0, 0, .08)]


def parts_shared(one, other):
    image = Image.frombytes('L', (SIDE, SIDE), one)
    return max(parts_one(cropped(image, *sides).tobytes(), other)
               for sides in LOOKUPS)


def parts_one(one, other):
    a = duplicates._page(fingerprint.Sample(b'a' * 8, one))
    b = duplicates._page(fingerprint.Sample(b'b' * 8, other))
    if not a.bits or not b.bits:
        return -1
    return sum(a.bits[at:at + 12] == b.bits[at:at + 12]
               for at in range(0, 60, 12))


def variants(cover):
    width, height = cover.size

    def crop(l, t, r, b):
        return cover.crop((int(width * l), int(height * t),
                           width - int(width * r), height - int(height * b)))

    def tagged(share, tall=0.05):
        tag = cover.copy()
        ImageDraw.Draw(tag).rectangle(
            (width * (1 - share), height * (1 - tall), width, height),
            fill='black')
        return tag

    small = io.BytesIO()
    cover.resize((width // 2, height // 2)).save(small, 'JPEG', quality=20)
    small.seek(0)
    return [
        ('JPEG 20, half', fingerprint.picture_of(small)[0]),
        ('white frame', picture(ImageOps.expand(cover, 40, 'white'))),
        ('crop 2% each', picture(crop(.02, .02, .02, .02))),
        ('crop 5% each', picture(crop(.05, .05, .05, .05))),
        ('crop 8% each', picture(crop(.08, .08, .08, .08))),
        ('cut 4% left', picture(crop(.04, 0, 0, 0))),
        ('cut 8% top', picture(crop(0, .08, 0, 0))),
        ('crop 3/1/5/2', picture(crop(.03, .01, .05, .02))),
        ('tag 25% corner', picture(tagged(.25))),
        ('tag full width', picture(tagged(1.0))),
        ('tag 40% x 8%', picture(tagged(.4, .08))),
        ('rotated 1 deg', picture(cover.rotate(1, Image.Resampling.BICUBIC,
                                               fillcolor='white'))),
        ('crop 5% + JPEG', picture(crop(.05, .05, .05, .05), 'JPEG',
                                   quality=30)),
    ]


def main():
    for kind, make in (('on white', lambda s: drawn_page(s).convert('RGB')),
                       ('edge to edge', edge_to_edge)):
        cover = make(1)
        original = picture(cover)
        print('== %s' % kind)
        for name, other in variants(cover):
            plain = fingerprint.difference(original, other)
            best, tries = tolerant(original, other)
            trimmed, _ = tolerant(original, other, trim=10)
            print('  %-16s plain %5.1f  parts %2d/%2d  crops %5.1f  trimmed %5.1f'
                  '  (%d tries)' % (name, plain, parts_one(original, other), parts_shared(original, other),
                                    best, trimmed, tries))
    pages = [picture(drawn_page(seed).convert('RGB')) for seed in range(200)]
    pages += [picture(edge_to_edge(seed)) for seed in range(1000, 1200)]
    plains, low = [], []
    started = time.perf_counter()
    for i in range(len(pages)):
        for j in range(i + 1, len(pages)):
            plain = fingerprint.difference(pages[i], pages[j])
            plains.append(plain)
            if plain < 45:
                best, _ = tolerant(pages[i], pages[j])
                trimmed, _ = tolerant(pages[i], pages[j], trim=10)
                low.append((plain, best, trimmed, i, j))
    took = time.perf_counter() - started
    plains.sort()
    print('distinct pairs %d; plain min %.1f, 0.1%% %.1f, 1%% %.1f' % (
        len(plains), plains[0], plains[len(plains) // 1000],
        plains[len(plains) // 100]))
    print('under 45: %d pairs, %.1f s' % (len(low), took))
    for limit in (12, 15, 18):
        print('  crops <= %d: %d, trimmed <= %d: %d' % (
            limit, sum(b <= limit for _, b, _, _, _ in low), limit,
            sum(t <= limit for _, _, t, _, _ in low)))
    for row in sorted(low, key=lambda r: r[2])[:6]:
        print('  closest: plain %.1f crops %.1f trimmed %.1f (%d, %d)' % row)


main()
sys.stdout.flush()
import atexit  # noqa: E402
atexit._run_exitfuncs()
os._exit(0)
