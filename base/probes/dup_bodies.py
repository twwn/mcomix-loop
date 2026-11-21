"""Functions whose bodies (docstring aside) parse alike, in different places."""
import ast, glob, collections
groups = collections.defaultdict(list)
for p in sorted(glob.glob('mcomix/**/*.py', recursive=True)) + sorted(glob.glob('test/**/*.py', recursive=True)):
    t = ast.parse(open(p).read())
    for fn in ast.walk(t):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        body = fn.body
        if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], 'value', None), ast.Constant):
            body = body[1:]
        size = sum(1 for b in body for _ in ast.walk(b))
        if size < 40:
            continue
        key = ast.dump(ast.Module(body=body, type_ignores=[]))
        groups[key].append('%s:%d %s' % (p, fn.lineno, fn.name))
for key, places in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    if len(places) > 1:
        print(len(places), '; '.join(places))
