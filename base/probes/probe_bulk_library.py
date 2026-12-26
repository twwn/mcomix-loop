import os, time, gc
from .test_library import _LibraryWindowTest
from . import pump
from mcomix import constants, page_marks
class P(_LibraryWindowTest):
    def _fill(self, d, n, kept, tag):
        b=d.backend; w=os.path.join(self.tmp_dir,'w'+tag); os.makedirs(w+'/new'); open(w+'/x','w').close()
        b._con.execute('delete from Book')
        with b.transaction():
            for i in range(kept):
                b._con.execute('insert into Book (name,path,pages,format,size) values (?,?,?,?,?)',('k%d'%i,'/kept/%d/b%05d.cbz'%(i%50,i),10,1,1000+i))
            for i in range(n):
                b._con.execute('insert into Book (name,path,pages,format,size) values (?,?,?,?,?)',('b%d'%i,w+'/b%05d.cbz'%i,10,1,4))
        d.book_area.display_covers(constants.COLLECTION_ALL); pump()
        return w, b._con.execute('select id from Book where path like ?',(w+'%',)).fetchall()
    def test_p(self):
        d=self._open_all(); b=d.backend; d.book_area.stop_update()
        shelf=b.add_collection('Shelf'); print()
        def t(name, n, f):
            gc.collect(); s=time.perf_counter(); f(); a=time.perf_counter()-s; pump(); print('%-22s %5d: %.3f s, settled %.3f'%(name,n,a,time.perf_counter()-s))
        for n,kept in ((250,2000),(500,2000),(1000,2000)):
            w,ids=self._fill(d,n,kept,'a%d'%n)
            d.book_area.stop_update()
            t('file', n, lambda: d.book_area.file_books(ids, shelf, False))
            d.book_area._covers.select_positions(list(range(kept, kept+n))); pump()
            t('mark read', n, d.book_area._mark_read)
            t('mark unread', n, d.book_area._mark_unread)
            t('info selected', n, lambda: d.update_info(d.book_area._covers.get_selected_positions()))
            t('sort', n, d.book_area.set_sort_order)
            t('show', n, lambda: d.book_area.display_covers(constants.COLLECTION_ALL)); d.book_area.stop_update()
            found=[]
            for i in range(n):
                p=w+'/new/b%05d.cbz'%i; open(p,'w').write('zip!'); found.append(p)
            e=type('E',(),dict(directory=w,recursive=True))
            t('scan follows', n, lambda: print(len(d._follow_and_remove(found,e)[0]),end=' '))
            t('relocate', n, lambda: d.relocate_books(w+'/new', w))
            t('clean', n, d.collection_area._clean_collection)
