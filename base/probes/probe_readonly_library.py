import contextlib, io, sqlite3, sys, traceback, unittest.mock
from mcomix import constants, column_list, file_actions, last_read_page
from mcomix.preferences import prefs
from mcomix.library import watchlist, join_dialog
from .test_library import _OneBookTest
from . import pump
class P(_OneBookTest):
    def test_p(self):
        d=self.dialog; b=d.backend; area=d.book_area; c=d.collection_area
        shelf=b.add_collection('Shelf'); other=b.add_collection('Other')
        book=self._item().uid
        b.watchlist.add_directory(self.tmp_dir)
        area._covers.select_positions([0])
        b._con.execute('pragma query_only=on')
        out=[]
        def t(name, f):
            d._message=None
            hooked=[]
            with unittest.mock.patch.object(sys,'excepthook',lambda *a: hooked.append(a[1])):
                try: r=f(); e=None
                except Exception as x: r=None; e=x
                pump()
            out.append('%-28s ret=%r raised=%r later=%r told=%r'%(name,r,e,hooked,d._message))
        t('mark read', lambda: area._mark_books(True))
        t('file books', lambda: area.file_books([book], shelf, False))
        t('move books', lambda: area.file_books([book], shelf, True))
        t('remove collection', lambda: c._removed(other))
        t('rename', lambda: c._rename_answered(-5, other, 'New'))
        t('duplicate', lambda: (c.select_collection(shelf) if hasattr(c,'select_collection') else None, c._duplicate_collection()))
        t('nest', lambda: b.add_collection_to_collection(other, shelf))
        t('order', lambda: b.set_collection_order(shelf,[book]))
        t('clean', lambda: c.clean_collection(None))
        t('relocate', lambda: d.relocate_books(self.tmp_dir, '/elsewhere'))
        t('chosen cover', lambda: b.set_chosen_cover(self.path,'x.png'))
        t('follow_pages', lambda: file_actions.follow_pages(self.path,{'01.png':'02.png'}))
        t('follow_book', lambda: file_actions.follow_book(self.path,self.path+'x'))
        t('watch add', lambda: b.watchlist.add_directory('/tmp'))
        t('set_page', lambda: last_read_page.LastReadPage(b).set_page(self.path,1))
        t('clear_page', lambda: last_read_page.LastReadPage(b).clear_page(self.path))
        t('clear_all', lambda: last_read_page.LastReadPage(b).clear_all())
        t('add_book', lambda: b.add_book(self.path))
        t('fingerprint', lambda: b.fingerprints() and None)
        t('remove', lambda: area.remove_from_library([book]))
        print('\n'+'\n'.join(out))
        b._con.execute('pragma query_only=off')
