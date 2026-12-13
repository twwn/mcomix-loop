"""families.py [MIN_SHARED] [root]: pairs of classes in different files under
<root> (mcomix/ by default, all subfolders) that define MIN_SHARED (4) or more
methods of the same name, dunders, do_* overrides and names a base under
<root> already defines aside, most shared first:
parallel classes doing one job each, whose shared part a base class or helper
may hold. Pure ast; runs nothing."""
import ast, itertools, pathlib, sys
MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 4
ROOT = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else 'mcomix')
classes = []
for path in sorted(ROOT.rglob('*.py')):
    for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
        if isinstance(node, ast.ClassDef):
            names = {f.name for f in node.body
                     if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))
                     and not f.name.startswith('__') and not f.name.startswith('do_')}
            bases = {ast.unparse(b) for b in node.bases}
            classes.append((str(path), node.name, node.lineno, names, bases))
# Names a class takes from a base defined under <root> are overrides of
# one interface, not a family: left out, up the whole chain.
by_name = {}
for c in classes:
    by_name.setdefault(c[1], []).append(c)


def inherited(c, seen=()):
    names = set()
    for base in c[4]:
        for parent in by_name.get(base.split('.')[-1], []):
            if parent[1] not in seen:
                names |= parent[3] | inherited(parent, seen + (parent[1],))
    return names


rows = []
for a, b in itertools.combinations(classes, 2):
    if a[0] == b[0]:
        continue
    shared = (a[3] & b[3]) - inherited(a) - inherited(b)
    if len(shared) >= MIN:
        rows.append((len(shared), a, b, shared))
rows.sort(key=lambda r: -r[0])
for n, a, b, shared in rows:
    print(n, f'{a[0]}:{a[2]} {a[1]}({",".join(sorted(a[4]))})',
          f'{b[0]}:{b[2]} {b[1]}({",".join(sorted(b[4]))})', ' '.join(sorted(shared)))
