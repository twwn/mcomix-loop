import ast, glob, collections
defs = collections.defaultdict(list)
calls = collections.defaultdict(list)
trees = {}
for p in sorted(glob.glob('mcomix/**/*.py', recursive=True)):
    trees[p] = t = ast.parse(open(p).read())
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            defs[n.name].append((p, n))
        elif isinstance(n, ast.Call):
            f = n.func
            name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else None
            if name:
                calls[name].append((p, n))
for name, ds in defs.items():
    if len(ds) != 1 or name.startswith('__') or name not in calls:
        continue
    p, fn = ds[0]
    a = fn.args
    pos = [x.arg for x in a.posonlyargs + a.args]
    is_method = pos and pos[0] in ('self', 'cls')
    if is_method: pos = pos[1:]
    defaults = dict(zip([x.arg for x in a.posonlyargs + a.args][-len(a.defaults):] if a.defaults else [], a.defaults))
    defaults.update({k.arg: d for k, d in zip(a.kwonlyargs, a.kw_defaults) if d is not None})
    names = pos + [k.arg for k in a.kwonlyargs]
    cs = calls[name]
    if any(any(isinstance(x, ast.Starred) for x in c.args) or any(k.arg is None for k in c.keywords) for _, c in cs):
        continue
    for i, param in enumerate(names):
        vals = []
        for _, c in cs:
            v = None
            if i < len(pos) and i < len(c.args):
                v = c.args[i]
            for k in c.keywords:
                if k.arg == param: v = k.value
            vals.append(ast.unparse(v) if v is not None else '<default>')
        uniq = set(vals)
        if len(uniq) == 1 and len(cs) >= 2:
            v = vals[0]
            if v == '<default>':
                print('NEVER-PASSED %s:%d %s(%s) default=%s calls=%d' % (p, fn.lineno, name, param, ast.unparse(defaults[param]) if param in defaults else '?', len(cs)))
            else:
                try:
                    ast.literal_eval(v)
                except Exception:
                    continue
                print('SAME %s:%d %s(%s)=%s calls=%d%s' % (p, fn.lineno, name, param, v, len(cs), '' if param not in defaults else ' default=' + ast.unparse(defaults[param])))
