"""List imports inside functions in test/, per file, and whether the module
already imports the same name at top level."""
import ast, glob, collections
tot = collections.Counter()
for path in sorted(glob.glob('test/*.py')):
    tree = ast.parse(open(path).read())
    top = set()
    for n in tree.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            top.add(ast.unparse(n))
    local = []
    for f in ast.walk(tree):
        if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for n in ast.walk(f):
                if isinstance(n, (ast.Import, ast.ImportFrom)):
                    local.append((n.lineno, ast.unparse(n)))
    local = sorted(set(local))
    if local:
        c = collections.Counter(s for _, s in local)
        tot[path] = len(local)
        print(path, len(local), dict(c.most_common(6)))
print(sum(tot.values()), 'in', len(tot), 'files')
