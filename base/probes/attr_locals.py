"""self.<name> stored and loaded only inside one method: a local in disguise."""
import ast, glob, collections, re
stores = collections.defaultdict(list); loads = collections.defaultdict(list)
alltext = ''
for p in sorted(glob.glob('mcomix/**/*.py', recursive=True)) + sorted(glob.glob('test/**/*.py', recursive=True)):
    src = open(p).read(); alltext += src
    t = ast.parse(src)
    for fn in ast.walk(t):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for n in ast.walk(fn):
            if isinstance(n, ast.Attribute):
                key = n.attr
                where = (p, fn.name, fn.lineno)
                if isinstance(n.ctx, ast.Store):
                    stores[key].append((where, isinstance(n.value, ast.Name) and n.value.id == 'self'))
                elif isinstance(n.ctx, ast.Load):
                    loads[key].append(where)
for name, ss in sorted(stores.items()):
    if not all(s for _, s in ss):
        continue
    places = {w for w, _ in ss} | set(loads[name])
    # every store and load of .name anywhere is in one function (nested defs count separately)
    if len(places) == 1 and loads[name] and len(re.findall(r"['\"]%s['\"]" % re.escape(name), alltext)) == 0:
        (p, f, l), = places
        if p.startswith('mcomix/'):
            print('%s:%d %s self.%s stores=%d loads=%d' % (p, l, f, name, len(ss), len(loads[name])))
