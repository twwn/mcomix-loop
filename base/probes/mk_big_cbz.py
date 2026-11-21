import sys, zipfile
src = zipfile.ZipFile(sys.argv[1])
names = [n for n in src.namelist() if not n.endswith('/')]
with zipfile.ZipFile(sys.argv[2], 'w', zipfile.ZIP_STORED) as out:
    for i in range(200):
        out.writestr('p%03d.jpg' % i, src.read(names[i % len(names)]))
print(len(names))
