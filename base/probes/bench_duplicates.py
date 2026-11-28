"""Time duplicates.find over N books of independent made-up pictures,
with every 50th given a slightly changed copy: prof81b.py N.
Run from the tree, under Xvfb."""
import io
import random
import sys
import time

sys.path.insert(0, '.')
import test  # noqa: F401  the MComixTest redirections happen at import
from PIL import Image

lib = __import__('mcomix.library.duplicates', fromlist=['x'])
fp = __import__('mcomix.library.fingerprint', fromlist=['x'])
chance = random.Random(5)


def picture():
    small = Image.frombytes('L', (4, 6), bytes(
        chance.randrange(256) for _ in range(24)))
    page = small.resize((120, 180), Image.Resampling.BICUBIC)
    data = io.BytesIO()
    page.save(data, 'PNG')
    data.seek(0)
    return fp.picture_of(data)[0]


n = int(sys.argv[1])
books = {}
for book in range(n):
    books[book] = fp.Fingerprint(book, 0, 4, tuple(
        fp.Sample(b'%08d' % (book * 4 + page), picture())
        for page in range(4)))
for book in range(0, n, 50):
    copy = tuple(fp.Sample(b'c' + s.file_hash[1:],
                           bytes(min(255, v + 3) for v in s.picture))
                 for s in books[book].samples)
    books[n + book] = fp.Fingerprint(n + book, 0, 4, copy)
started = time.perf_counter()
found = lib.find(books, lambda b, f: None)
right = sum(1 for g in found if len(g.books) == 2
            and g.books[1] - g.books[0] == n)
print(len(books), 'books', round(time.perf_counter() - started, 2), 's',
      len(found), 'groups,', right, 'of', len(range(0, n, 50)),
      'copies found, sizes', sorted({len(g.books) for g in found}))
