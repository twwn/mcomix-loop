import ast, glob, sys
hits = []
for p in sorted(glob.glob('mcomix/**/*.py', recursive=True) + glob.glob('test/**/*.py', recursive=True)):
    tree = ast.parse(open(p, encoding='utf-8').read(), p)
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            f = n.func.id; a = n.args[0] if n.args else None
            if f in ('any', 'all', 'sum', 'min', 'max', 'tuple', 'set', 'frozenset', 'sorted', 'dict') and isinstance(a, ast.ListComp):
                hits.append((p, n.lineno, f + '([listcomp])'))
            if f in ('sorted', 'list', 'tuple', 'len', 'set') and isinstance(a, ast.Call) and isinstance(a.func, ast.Name) and a.func.id in ('list', 'sorted', 'tuple') and f != 'set':
                hits.append((p, n.lineno, '%s(%s(...))' % (f, a.func.id)))
            if f == 'list' and isinstance(a, (ast.ListComp, ast.GeneratorExp)):
                hits.append((p, n.lineno, 'list(comp)'))
            if f == 'len' and isinstance(a, ast.ListComp):
                hits.append((p, n.lineno, 'len([listcomp])'))
        if isinstance(n, (ast.ListComp, ast.GeneratorExp, ast.SetComp)) and len(n.generators) == 1:
            g = n.generators[0]
            if not g.ifs and isinstance(n.elt, ast.Name) and isinstance(g.target, ast.Name) and n.elt.id == g.target.id:
                hits.append((p, n.lineno, 'identity comp'))
        if isinstance(n, ast.Compare) and len(n.ops) == 1 and isinstance(n.ops[0], (ast.In, ast.NotIn)) and isinstance(n.comparators[0], ast.Call) and isinstance(n.comparators[0].func, ast.Name) and n.comparators[0].func.id in ('list', 'sorted'):
            hits.append((p, n.lineno, 'in list(...)'))
for h in hits:
    print('%s:%d %s' % h)
print(len(hits), 'hits')
