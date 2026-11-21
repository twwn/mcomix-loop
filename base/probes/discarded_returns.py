import ast, glob, collections
defs = collections.defaultdict(list); uses = collections.Counter(); discarded = collections.Counter()
for p in sorted(glob.glob('mcomix/**/*.py', recursive=True)):
    t = ast.parse(open(p).read())
    parents = {}
    for n in ast.walk(t):
        for c in ast.iter_child_nodes(n): parents[c] = n
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            rets = [r for r in ast.walk(n) if isinstance(r, ast.Return) and r.value is not None and not (isinstance(r.value, ast.Constant) and r.value.value is None)]
            # only returns belonging to this function, not nested
            own = [r for r in rets if next((a for a in iter(lambda r=r: None, 0)), None) is None]
            if rets and not n.name.startswith('__') and not n.name.startswith('do_'):
                defs[n.name].append((p, n.lineno, ast.unparse(n.returns) if n.returns else ''))
        elif isinstance(n, ast.Call):
            f = n.func
            name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else None
            if name:
                uses[name] += 1
                if isinstance(parents.get(n), ast.Expr): discarded[name] += 1
        elif isinstance(n, (ast.Attribute, ast.Name)):
            nm = n.attr if isinstance(n, ast.Attribute) else n.id
            par = parents.get(n)
            if not (isinstance(par, ast.Call) and par.func is n):
                uses['REF:' + nm] += 1
for name, ds in sorted(defs.items()):
    if len(ds) == 1 and uses[name] >= 1 and uses[name] == discarded[name] and uses['REF:' + name] == 0:
        p, l, r = ds[0]
        if r in ('bool',):  # GLib source callbacks return bool
            continue
        print('%s:%d %s -> %s calls=%d all discarded' % (p, l, name, r, uses[name]))
