"""List expressions in test/ that equal a helper's returned expression in
test/__init__.py, with the helper's parameters as wildcards."""
import ast, glob, sys

BOUND = set()

def bound(expr):
    BOUND.clear()
    for n in ast.walk(expr):
        if isinstance(n, ast.comprehension):
            BOUND.update(x.id for x in ast.walk(n.target) if isinstance(x, ast.Name))

def norm(node, params):
    if isinstance(node, ast.Name) and node.id in params:
        return 'ARG'
    if isinstance(node, ast.Name) and node.id in BOUND:
        return ('Name', (('id', 'V'),))
    if isinstance(node, ast.AST):
        fields = []
        for name, value in ast.iter_fields(node):
            if name == 'ctx':
                continue
            fields.append((name, norm(value, params)))
        return (type(node).__name__, tuple(fields))
    if isinstance(node, list):
        return tuple(norm(x, params) for x in node)
    return node

def match(pattern, cand):
    if pattern == 'ARG':
        return True
    if isinstance(pattern, tuple) and isinstance(cand, tuple):
        return len(pattern) == len(cand) and all(match(p, c) for p, c in zip(pattern, cand))
    return pattern == cand

helpers = []
HELPERS = sys.argv[2] if len(sys.argv) > 2 else 'test/__init__.py'
tree = ast.parse(open(HELPERS).read())
for node in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
    if isinstance(node, ast.FunctionDef):
        rets = [n for n in ast.walk(node) if isinstance(n, ast.Return) and n.value is not None]
        params = {a.arg for a in node.args.args}
        for r in rets:
            size = sum(1 for _ in ast.walk(r.value))
            if size >= 8:
                bound(r.value); helpers.append((node.name, node.lineno, norm(r.value, params), size, node.end_lineno))
for path in sorted(glob.glob(sys.argv[1] if len(sys.argv) > 1 else 'test/*.py', recursive=True)):
    t = ast.parse(open(path).read())
    for n in ast.walk(t):
        if not isinstance(n, ast.expr):
            continue
        bound(n); c = norm(n, set())
        for name, line, pat, size, end in helpers:
            if match(pat, c):
                if path == HELPERS and line <= n.lineno <= end:
                    continue
                print('%s:%d  %s (line %d, %d nodes)' % (path, n.lineno, name, line, size))
