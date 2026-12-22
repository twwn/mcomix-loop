"""The library's Folders section at 40,000 books: get_folder_tree(), a
folder's books and the section's own, and the plan of the range."""
import os, sys, time, unittest
sys.path.insert(0, os.getcwd())
from test import MComixTest
from mcomix import constants


class Probe(MComixTest):
    def test_bench(self):
        os.makedirs(constants.DATA_DIR, exist_ok=True)
        from mcomix.library import backend
        lib = backend.LibraryBackend()
        N = 40000
        with lib.transaction():
            for i in range(N):
                path = '/lib/s%d/v%d/b%d.cbz' % (i // 10 % 4000, i % 2, i)
                lib.execute('insert into book (id, name, path, pages, format, size) values (?, ?, ?, ?, ?, ?)',
                            (i + 1, 'b%d' % i, path, 20, 0, 1))
            lib.execute("insert into watchlist (path, collection, recursive) values ('/lib', null, 1)")

        def median(call):
            times = []
            for _ in range(5):
                t = time.perf_counter(); result = call(); times.append(time.perf_counter() - t)
            return result, sorted(times)[2] * 1e3
        tree, ms = median(lib.get_folder_tree)
        print('tree: %d groups, %d folders, median %.1f ms' % (len(tree), sum(map(len, tree.values())), ms), flush=True)
        _, ms = median(lib.get_folders)
        print('folders: median %.1f ms' % ms, flush=True)
        folder = lib.get_collection_by_id(backend.folder_id('/lib/s7'))
        books, ms = median(folder.get_books)
        print('one folder: %d books, median %.1f ms (lookup included above)' % (len(books), ms), flush=True)
        _, ms = median(lambda: lib.get_collection_by_id(backend.folder_id('/lib/s7')))
        print('lookup by id: median %.1f ms' % ms, flush=True)
        heading = lib.get_collection_by_id(constants.COLLECTION_FOLDERS)
        books, ms = median(heading.get_books)
        print('heading: %d books, median %.1f ms' % (len(books), ms), flush=True)
        from mcomix.library import backend_types
        print('plan:', lib._con.execute('explain query plan select id from book where (book.path >= ? and book.path < ?)', backend_types.folder_range('/lib/s7')).fetchall(), flush=True)
        lib.close()


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0], 'Probe'], exit=False); sys.stdout.flush(); import atexit; atexit._run_exitfuncs(); os._exit(0)
