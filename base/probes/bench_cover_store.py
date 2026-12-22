"""Files against an SQLite table as the library's cover store.

Usage: python3 -I bench_cover_store.py <empty work dir> [N] [SIZE]

Writes N blobs of SIZE bytes (default 10000 x 41000, the median WebP
cover at 500 px) as one file each, named as MComix names them (md5 hex,
written to a temporary name and renamed in), and as rows of an SQLite
table (WAL, synchronous NORMAL), then times: writing, one transaction
per blob and all in one; reading a shelf of 60 random covers and all of
them, warm and cold (cold = posix_fadvise DONTNEED on every file and on
the database first, which drops them from the page cache without root);
an existence check; the daily sweep (scandir + stat against a kept
set); and the space each takes (st_blocks).  Imports nothing of MComix.
"""
import hashlib
import os
import random
import sqlite3
import sys
import tempfile
import time

work = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 10000
SIZE = int(sys.argv[3]) if len(sys.argv) > 3 else 41000
files = os.path.join(work, 'files')
os.makedirs(files, exist_ok=True)
dbpath = os.path.join(work, 'covers.db')
rng = random.Random(1)
keys = [hashlib.md5(f'file:///books/{i}.cbz'.encode()).hexdigest()
        for i in range(N)]
blob = os.urandom(SIZE)


def blobs_of(i):
    # Vary the size by +-30 %, as covers do.
    return blob[:int(SIZE * (0.7 + 0.6 * ((i * 7919) % 1000) / 1000))]


def timed(label, function):
    start = time.perf_counter()
    result = function()
    print(f'{label}: {1000 * (time.perf_counter() - start):.1f} ms', flush=True)
    return result


def write_files():
    for i, key in enumerate(keys):
        handle, temporary = tempfile.mkstemp(dir=files, suffix='.tmp')
        with os.fdopen(handle, 'wb') as file:
            file.write(blobs_of(i))
        os.replace(temporary, os.path.join(files, key + '.webp'))


def connect():
    connection = sqlite3.connect(dbpath, isolation_level=None)
    connection.execute('pragma journal_mode=wal')
    connection.execute('pragma synchronous=normal')
    connection.execute('create table if not exists cover'
                       ' (key text primary key, data blob)')
    return connection


def write_db_each(connection):
    for i, key in enumerate(keys):
        connection.execute('insert or replace into cover values (?, ?)',
                           (key, blobs_of(i)))


def write_db_one(connection):
    connection.execute('begin')
    for i, key in enumerate(keys):
        connection.execute('insert or replace into cover values (?, ?)',
                           (key, blobs_of(i)))
    connection.execute('commit')


def drop_cache():
    # Dirty pages are not dropped: write everything back first.
    os.sync()
    for entry in os.scandir(files):
        fd = os.open(entry.path, os.O_RDONLY)
        os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
        os.close(fd)
    for name in ('covers.db', 'covers.db-wal'):
        path = os.path.join(work, name)
        if os.path.exists(path):
            fd = os.open(path, os.O_RDONLY)
            os.fdatasync(fd)
            os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
            os.close(fd)


def read_files(chosen):
    total = 0
    for key in chosen:
        with open(os.path.join(files, key + '.webp'), 'rb') as file:
            total += len(file.read())
    return total


def read_db(connection, chosen):
    total = 0
    for key in chosen:
        row = connection.execute('select data from cover where key = ?',
                                 (key,)).fetchone()
        total += len(row[0])
    return total


def space(paths):
    return sum(os.stat(path).st_blocks * 512 for path in paths)


print(f'N={N} SIZE={SIZE} on {work}', flush=True)
timed('write files (mkstemp, write, replace)', write_files)
connection = connect()
timed('write db, one transaction per blob', lambda: write_db_each(connection))
connection.execute('delete from cover')
connection.execute('vacuum')
timed('write db, one transaction', lambda: write_db_one(connection))
connection.execute('pragma wal_checkpoint(truncate)')
data = sum(len(blobs_of(i)) for i in range(N))
file_paths = [entry.path for entry in os.scandir(files)]
print(f'space: data {data / 1e6:.1f} MB; files {space(file_paths) / 1e6:.1f} MB'
      f' in {len(file_paths)} files; db {space([dbpath]) / 1e6:.1f} MB',
      flush=True)
shelf = rng.sample(keys, 60)
for round_ in range(3):
    drop_cache()
    timed(f'cold shelf of 60, files (round {round_})', lambda: read_files(shelf))
    timed(f'warm shelf of 60, files (round {round_})', lambda: read_files(shelf))
    drop_cache()
    connection.close()
    connection = connect()
    timed(f'cold shelf of 60, db (round {round_})', lambda: read_db(connection, shelf))
    timed(f'warm shelf of 60, db (round {round_})', lambda: read_db(connection, shelf))
everything = list(keys)
rng.shuffle(everything)
drop_cache()
timed('cold all, files', lambda: read_files(everything))
timed('warm all, files', lambda: read_files(everything))
drop_cache()
connection.close()
connection = connect()
timed('cold all, db', lambda: read_db(connection, everything))
timed('warm all, db', lambda: read_db(connection, everything))
timed('exists x60, stat', lambda: [os.path.exists(os.path.join(files, k + '.webp')) for k in shelf])
timed('exists x60, db', lambda: [connection.execute('select 1 from cover where key = ?', (k,)).fetchone() for k in shelf])
kept = set(keys[: N - N // 10])


def sweep_files():
    removed = 0
    for entry in os.scandir(files):
        if entry.name[:-5] in kept:
            continue
        entry.stat()
        removed += 1
    return removed


def sweep_db():
    connection.execute('create temp table kept (key text primary key)')
    connection.executemany('insert into kept values (?)', ((k,) for k in kept))
    n = connection.execute('select count(*) from cover where key not in'
                           ' (select key from kept)').fetchone()[0]
    connection.execute('drop table kept')
    return n


timed('sweep scan, files (no removal)', sweep_files)
timed('sweep scan, db (no removal)', sweep_db)
connection.close()
