import ast, collections, glob, re
files = sorted(glob.glob('test/**/*.py', recursive=True))
alltext = '\n'.join(open(p).read() for p in files + sorted(glob.glob('mcomix/**/*.py', recursive=True)))
words = collections.Counter(re.findall(r'\w+', alltext))
for path in files:
    tree = ast.parse(open(path).read())
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            n = node.name
            if n.startswith(('__', 'test', 'setUp', 'tearDown', 'do_')) or n.endswith('Test'):
                continue
            if words[n] <= 1:
                print('%s:%d %s' % (path, node.lineno, n))
