"""Lossless WebP of PNG pages: size and encode time by method and
quality (the encoder's effort), and what `pngquant --speed 1` before it
would gain and lose.

No mcomix import; plain python3 from the checkout.  Argument: a work
directory.  Pages: the Pepper&Carrot book's four, decoded to PNG; four
synthetic 1800x2600 line-art pages (colour, screentone, grey); a grey
scan with sensor noise; and a 16-grey page (a scan already reduced)."""
import io
import os
import random
import subprocess
import sys
import time
import zipfile

from PIL import Image, ImageDraw, ImageFilter

work = sys.argv[1]
os.makedirs(work, exist_ok=True)
BOOK = 'test/files/pepper-and-carrot/Pepper-and-Carrot_E01_The-Potion-of-Flight.cbz'
pages = []
with zipfile.ZipFile(BOOK) as book:
    for name in book.namelist():
        if name.endswith('.jpg'):
            png = os.path.join(work, 'pc-%s.png' % name[-7:-4])
            Image.open(io.BytesIO(book.read(name))).convert('RGB').save(png)
            pages.append(png)


def lineart(seed, size=(1800, 2600), tone=False, grey=False):
    rnd = random.Random(seed)
    im = Image.new('L' if grey else 'RGB', size, 255 if grey else (255, 255, 255))
    d = ImageDraw.Draw(im)
    w, h = size
    ink = 0 if grey else (0, 0, 0)
    for _ in range(6):
        x0, y0 = rnd.randrange(0, w // 2), rnd.randrange(0, h // 2)
        d.rectangle((x0, y0, x0 + rnd.randrange(300, w // 2), y0 + rnd.randrange(300, h // 2)),
                    outline=ink, width=6)
    for _ in range(900):
        pts = [(rnd.randrange(w), rnd.randrange(h))]
        for _ in range(4):
            x, y = pts[-1]
            pts.append((x + rnd.randrange(-60, 61), y + rnd.randrange(-60, 61)))
        d.line(pts, fill=ink, width=rnd.choice((1, 2, 3)))
    if not grey:
        for _ in range(40):
            x, y = rnd.randrange(w), rnd.randrange(h)
            d.ellipse((x, y, x + 200, y + 150), fill=tuple(rnd.randrange(256) for _ in range(3)))
    if tone:
        for y in range(0, h // 3, 8):
            for x in range(0, w, 8):
                d.ellipse((x, y, x + 3, y + 3), fill=0 if grey else (90, 90, 90))
    return im.filter(ImageFilter.SMOOTH)


for i, (tone, grey) in enumerate([(False, False), (True, False), (True, True), (False, True)]):
    path = os.path.join(work, 'art-%d.png' % i)
    lineart(i, tone=tone, grey=grey).save(path)
    pages.append(path)
scan = lineart(7, grey=True)
noise = Image.effect_noise(scan.size, 6)
scan = Image.blend(scan, noise.point(lambda v: v), 0.08)
path = os.path.join(work, 'scan-noise.png')
scan.save(path)
pages.append(path)
path = os.path.join(work, 'scan-16grey.png')
lineart(8, grey=True).quantize(16).convert('L').save(path)
pages.append(path)

SETTINGS = [(4, 80), (4, 100), (5, 90), (5, 100), (6, 80), (6, 100)]


def webp(picture, method, quality):
    buf = io.BytesIO()
    t = time.perf_counter()
    picture.save(buf, 'WEBP', lossless=True, quality=quality, method=method, exact=True)
    return buf.getvalue(), time.perf_counter() - t


print('%-15s %7s ' % ('page', 'png kB') + ' '.join('%15s' % ('m%d q%d kB/ms' % s) for s in SETTINGS))
totals = {s: [0, 0.0] for s in SETTINGS}
total_png = 0
rows = []
for path in pages:
    with Image.open(path) as picture:
        picture.load()
        mode = 'RGBA' if picture.has_transparency_data else 'RGB'
        pixels = picture.convert(mode)
    size = os.path.getsize(path)
    total_png += size
    cells = []
    for method, quality in SETTINGS:
        data, seconds = webp(pixels, method, quality)
        with Image.open(io.BytesIO(data)) as back:
            assert back.convert(mode).tobytes() == pixels.tobytes(), (path, method, quality)
        totals[(method, quality)][0] += len(data)
        totals[(method, quality)][1] += seconds
        cells.append('%7.0f %6.0f' % (len(data) / 1e3, seconds * 1e3))
    print('%-15s %7.0f ' % (os.path.basename(path), size / 1e3) + ' '.join('%15s' % c for c in cells))
    sys.stdout.flush()
print('%-15s %7.0f ' % ('total', total_png / 1e3)
      + ' '.join('%15s' % ('%5.1f%% %6.0f' % (100 * totals[s][0] / total_png, totals[s][1] * 1e3))
                 for s in SETTINGS))

print('\npngquant --speed 1 first, then WebP m6 q100: same pixels? size against WebP of the original')
for path in pages:
    out = path + '.pq.png'
    t = time.perf_counter()
    code = subprocess.run(['pngquant', '--speed', '1', '--force', '--output', out, path],
                          capture_output=True).returncode
    pq_ms = (time.perf_counter() - t) * 1e3
    with Image.open(path) as picture:
        original = picture.convert('RGBA')
    best, _ = webp(original.convert('RGB'), 6, 100)
    if code != 0:
        print('%-15s pngquant exit %d' % (os.path.basename(path), code))
        continue
    with Image.open(out) as quantised:
        q = quantised.convert('RGBA')
    same = q.tobytes() == original.tobytes()
    differ = sum(1 for a, b in zip(q.tobytes(), original.tobytes()) if a != b)
    data, _ = webp(q.convert('RGB'), 6, 100)
    colours = original.getcolors(1 << 24)
    print('%-15s colours %8s pngquant %4.0f ms, same pixels %-5s (%5.1f%% of bytes differ), '
          'WebP of it %6.0f kB against %6.0f kB' % (
              os.path.basename(path), len(colours) if colours else '>16M', pq_ms, same,
              100 * differ / len(original.tobytes()), len(data) / 1e3, len(best) / 1e3))
    sys.stdout.flush()
