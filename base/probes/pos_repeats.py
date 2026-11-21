import ast, sys, os, collections
root = sys.argv[1]
defs = collections.defaultdict(list)
calls = []
for dp, _, fs in os.walk(root):
    for f in fs:
        if not f.endswith('.py'): continue
        p = os.path.join(dp, f)
        for n in ast.walk(ast.parse(open(p).read())):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                a = n.args; pos = a.posonlyargs + a.args
                names = [x.arg for x in pos]
                is_method = names[:1] in (['self'], ['cls'])
                d = {}
                for i, dv in enumerate(a.defaults):
                    j = len(pos) - len(a.defaults) + i
                    if isinstance(dv, ast.Constant): d[j - is_method] = dv.value
                defs[n.name].append((d, a.vararg is not None))
            elif isinstance(n, ast.Call):
                name = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, 'id', None)
                if name: calls.append((p, n.lineno, name, n))
for p, ln, name, n in calls:
    ds = defs.get(name)
    if not ds or len(ds) != 1 or ds[0][1]: continue
    d = ds[0][0]
    if any(isinstance(x, ast.Starred) for x in n.args): continue
    for i, arg in enumerate(n.args):
        if i in d and isinstance(arg, ast.Constant) and arg.value == d[i] and type(arg.value) is type(d[i]) and i == len(n.args) - 1:
            print(f"{p}:{ln}: {name} positional {i} = {arg.value!r} repeats default")
