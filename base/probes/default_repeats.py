import ast, sys, os, collections
root = sys.argv[1]
defs = collections.defaultdict(list)  # name -> list of {kw: default}
calls = []
for dp, _, fs in os.walk(root):
    for f in fs:
        if not f.endswith('.py'): continue
        p = os.path.join(dp, f)
        t = ast.parse(open(p).read())
        for n in ast.walk(t):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                a = n.args
                pos = a.posonlyargs + a.args
                d = {}
                for arg, dv in zip(pos[len(pos)-len(a.defaults):], a.defaults):
                    if isinstance(dv, ast.Constant): d[arg.arg] = dv.value
                for arg, dv in zip(a.kwonlyargs, a.kw_defaults):
                    if isinstance(dv, ast.Constant): d[arg.arg] = dv.value
                defs[n.name].append(d)
            elif isinstance(n, ast.Call):
                name = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, 'id', None)
                if name: calls.append((p, n.lineno, name, n))
for p, ln, name, n in calls:
    ds = defs.get(name)
    if not ds: continue
    d = {k: v for k, v in ds[0].items() if all(k in o and o[k] == v for o in ds)}
    for kw in n.keywords:
        if kw.arg in d and isinstance(kw.value, ast.Constant) and kw.value.value == d[kw.arg] and type(kw.value.value) is type(d[kw.arg]):
            print(f"{p}:{ln}: {name}({kw.arg}={kw.value.value!r}) repeats default")
