"""PNG pages to lossless WebP: sizes, time, threads; and the lossy
options (WebP, AVIF) against the JPEG and PNG pages they would replace.

Run from the checkout under xvfb-run; argument: a work directory."""
import io
import math
import os
import random
import sys
import time
import zipfile

sys.path.insert(0, os.getcwd())
from PIL import Image, ImageDraw, ImageFilter, features  # noqa: E402

from mcomix import archive_packer  # noqa: E402

work = sys.argv[1]
os.makedirs(work, exist_ok=True)
BOOK = 'test/files/pepper-and-carrot/Pepper-and-Carrot_E01_The-Potion-of-Flight.cbz'

pages = {}  # name -> (PNG path, JPEG bytes or None)
with zipfile.ZipFile(BOOK) as book:
    for name in book.namelist():
        if name.endswith('.jpg'):
            data = book.read(name)
            png = os.path.join(work, 'pc-%s.png' % name[-7:-4])
            Image.open(io.BytesIO(data)).convert('RGB').save(png)
            pages[os.path.basename(png)] = (png, data)


def lineart(seed, size=(1800, 2600), tone=False, grey=False):
    rnd = random.Random(seed)
    im = Image.new('L' if grey else 'RGB', size, 255 if grey else (255, 255, 255))
    d = ImageDraw.Draw(im)
    w, h = size
    for _ in range(6):  # panels
        x0, y0 = rnd.randrange(0, w // 2), rnd.randrange(0, h // 2)
        d.rectangle((x0, y0, x0 + rnd.randrange(300, w // 2), y0 + rnd.randrange(300, h // 2)),
                    outline=0 if grey else (0, 0, 0), width=6)
    for _ in range(900):  # strokes
        pts = [(rnd.randrange(w), rnd.randrange(h))]
        for _ in range(4):
            x, y = pts[-1]
            pts.append((x + rnd.randrange(-60, 61), y + rnd.randrange(-60, 61)))
        d.line(pts, fill=0 if grey else (0, 0, 0), width=rnd.choice((1, 2, 3)))
    if not grey:
        for _ in range(40):  # flat colour fills
            x, y = rnd.randrange(w), rnd.randrange(h)
            d.ellipse((x, y, x + 200, y + 150),
                      fill=tuple(rnd.randrange(256) for _ in range(3)))
    if tone:  # screentone dots
        for y in range(0, h // 3, 8):
            for x in range(0, w, 8):
                d.ellipse((x, y, x + 3, y + 3), fill=0 if grey else (90, 90, 90))
    im = im.filter(ImageFilter.SMOOTH)  # antialiased edges
    return im


for i, (tone, grey) in enumerate([(False, False), (True, False), (True, True), (False, True)]):
    path = os.path.join(work, 'art-%d.png' % i)
    lineart(i, tone=tone, grey=grey).save(path, optimize=False)
    pages[os.path.basename(path)] = (path, None)

print('webp', features.check('webp'), 'avif', features.check('avif'))
print('%-12s %9s %9s %6s %7s' % ('page', 'png kB', 'webp kB', '%', 'ms'))
total_png = total_webp = 0
for name, (path, _) in sorted(pages.items()):
    t = time.perf_counter()
    out = archive_packer.webp_instead(path, work, name + '.webp')
    ms = (time.perf_counter() - t) * 1000
    a = os.path.getsize(path)
    b = os.path.getsize(out) if out else a
    total_png += a
    total_webp += b
    print('%-12s %9.0f %9.0f %6.1f %7.0f%s' % (name, a / 1e3, b / 1e3, 100 * b / a, ms,
                                               '' if out else ' kept'))
print('total', round(total_png / 1e3), round(total_webp / 1e3), round(100 * total_webp / total_png, 1))

# Threads: 24 copies of the line-art pages, 1 thread and the automatic count.
copies = []
for n in range(24):
    src = pages['art-%d.png' % (n % 4)][0]
    dst = os.path.join(work, 'copy-%02d.png' % n)
    with open(src, 'rb') as f, open(dst, 'wb') as g:
        g.write(f.read())
    copies.append(dst)
import concurrent.futures  # noqa: E402
for threads in (1, 4, archive_packer.webp_threads(copies)):
    t = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(threads) as pool:
        list(pool.map(lambda p: archive_packer.webp_instead(p, work, os.path.basename(p) + '.%d.webp' % threads), copies))
    print('24 pages, %2d threads: %.2f s' % (threads, time.perf_counter() - t))


def psnr(a, b):
    a = a.convert('RGB').tobytes()
    b = b.convert('RGB').tobytes()
    mse = sum((x - y) ** 2 for x, y in zip(a, b)) / len(a)
    return 99.0 if mse == 0 else 10 * math.log10(255 ** 2 / mse)


print('\nlossy, size as % of the page it replaces, PSNR dB against that page decoded, encode ms')
for name, (path, jpeg) in sorted(pages.items()):
    ref = Image.open(path).convert('RGB')
    if name.startswith('art') and name not in ('art-0.png', 'art-2.png'):
        continue
    base = len(jpeg) if jpeg else os.path.getsize(path)
    row = [name, 'jpeg' if jpeg else 'png']
    for fmt, kw in (('WEBP', {'quality': 90}), ('WEBP', {'quality': 75}),
                    ('AVIF', {'quality': 75}), ('AVIF', {'quality': 60})):
        if fmt == 'AVIF' and not features.check('avif'):
            continue
        buf = io.BytesIO()
        t = time.perf_counter()
        ref.save(buf, fmt, **kw)
        ms = (time.perf_counter() - t) * 1000
        dec = Image.open(io.BytesIO(buf.getvalue()))
        row.append('%s%d %.0f%% %.1fdB %.0fms' % (fmt[0], kw['quality'], 100 * buf.tell() / base, psnr(ref, dec), ms))
    print(' | '.join(row))
sys.stdout.flush()
import atexit  # noqa: E402
atexit._run_exitfuncs()
os._exit(0)
