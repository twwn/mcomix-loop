import os, time
from .test_library import _LibraryWindowTest
from . import pump
from mcomix import constants
class P(_LibraryWindowTest):
    def _fill(self, d, n, kept):
        b=d.backend; w=os.path.join(self.tmp_dir,'w%d.%d'%(n,kept)); os.makedirs(w); open(w+'/x','w').close()
        b._con.execute('delete from Book')
        with b.transaction():
            for i in range(kept):
                b._con.execute('insert into Book (name,path,pages,format,size) values (?,?,?,?,?)',('k%d'%i,'/kept/%d/b%05d.cbz'%(i%50,i),10,1,1000+i))
            for i in range(n):
                b._con.execute('insert into Book (name,path,pages,format,size) values (?,?,?,?,?)',('b%d'%i,w+'/b%05d.cbz'%i,10,1,1000+i))
        d.book_area.display_covers(constants.COLLECTION_ALL); pump()
        return w
    def test_p(self):
        d=self._open_all(); b=d.backend; d.book_area.stop_update()
        print()
        for n,kept in ((100,1000),(200,1000),(200,4000)):
            w=self._fill(d,n,kept)
            ids=b._con.execute('select id from Book where path like ?',(w+'%',)).fetchall()
            t=time.perf_counter(); d.book_area.remove_from_library(ids); t1=time.perf_counter()-t; pump()
            print('command: %d of %d books removed in %.3f s'%(n,n+kept,t1))
            os.rename(w, w+'x')
            w=self._fill(d,n,kept)
            entry=type('E',(),dict(directory=w,recursive=True))
            t=time.perf_counter(); r=d._follow_and_remove([],entry); t1=time.perf_counter()-t; pump()
            print('scan: %d of %d books removed in %.3f s %r'%(n,n+kept,t1,r))
            ids=b._con.execute('select id from Book limit ?',(2*n,)).fetchall()
            t=time.perf_counter(); r=b.join_books([ids[i:i+2] for i in range(0,2*n,2)]); t1=time.perf_counter()-t; pump()
            print('join: %d joined in %.3f s'%(r,t1))
