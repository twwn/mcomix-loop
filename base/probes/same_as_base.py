"""Methods and class attributes a class redefines exactly as a base class
in the same module (or test/__init__.py for tests) already has them.
Run from the checkout's root."""
import ast, glob
def classes(tree):
    return {c.name: c for c in ast.walk(tree) if isinstance(c, ast.ClassDef)}
init = classes(ast.parse(open('test/__init__.py').read()))
def members(c):
    out = {}
    for n in c.body:
        if isinstance(n, ast.FunctionDef):
            out[n.name] = ast.dump(ast.Module(body=[s for s in n.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))], type_ignores=[])) + ast.dump(n.args)
        elif isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            out[n.targets[0].id] = ast.dump(n.value)
    return out
for p in sorted(glob.glob('mcomix/**/*.py', recursive=True) + glob.glob('test/*.py')):
    cs = classes(ast.parse(open(p).read()))
    pool = dict(init) if p.startswith('test/') else {}
    pool.update(cs)
    for c in cs.values():
        mine = members(c)
        seen = set()
        todo = [b.id for b in c.bases if isinstance(b, ast.Name)]
        while todo:
            b = todo.pop(0)
            if b in seen or b not in pool:
                continue
            seen.add(b)
            theirs = members(pool[b])
            for name, d in mine.items():
                if name in theirs and theirs[name] == d:
                    print('%s %s.%s same as %s' % (p, c.name, name, b))
            todo += [x.id for x in pool[b].bases if isinstance(x, ast.Name)]
