import ast, collections, glob, re
files = sorted(glob.glob('mcomix/**/*.py', recursive=True))
alltext = '\n'.join(open(p).read() for p in files + sorted(glob.glob('test/**/*.py', recursive=True)) + sorted(glob.glob('*.py')) + sorted(glob.glob('win32/*.py')) + sorted(glob.glob('win32/*.spec')) )
words = collections.Counter(re.findall(r'\w+', alltext))
for path in files:
    tree = ast.parse(open(path).read())
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            n = node.name
            if n.startswith('__') or n.startswith('do_'):
                continue
            if words[n] <= 1:
                print('%s:%d %s' % (path, node.lineno, n))
