"""List runs of statements that do what a short function's whole body
does: functions of 2 or 3 statements (docstring aside) in the files of
<glob>, matched against every run of as many consecutive statements in
the same files. Parameters and names the body assigns are wildcards; the
body's final `return E` matches `E` returned, assigned or evaluated.

    python3 -I inline_bodies.py ['<glob>'] [<min nodes>]
"""
import ast, glob, sys

GLOB = sys.argv[1] if len(sys.argv) > 1 else 'mcomix/**/*.py'
MIN = int(sys.argv[2]) if len(sys.argv) > 2 else 20

def norm(node, wild):
    if isinstance(node, ast.Name) and node.id in wild:
        return 'ARG'
    if isinstance(node, ast.arg):
        return 'ARG'
    if isinstance(node, ast.AST):
        return (type(node).__name__, tuple((k, norm(v, wild))
                for k, v in ast.iter_fields(node) if k not in ('ctx', 'type_comment')))
    if isinstance(node, list):
        return tuple(norm(x, wild) for x in node)
    return node

def match(p, c):
    if p == 'ARG':
        return True
    if isinstance(p, tuple) and isinstance(c, tuple):
        return len(p) == len(c) and all(match(a, b) for a, b in zip(p, c))
    return p == c

def assigned(stmts):
    out = set()
    for s in stmts:
        for n in ast.walk(s):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                out.add(n.id)
            if isinstance(n, ast.comprehension):
                out.update(x.id for x in ast.walk(n.target) if isinstance(x, ast.Name))
    return out

def body(fn):
    b = fn.body
    if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant):
        b = b[1:]
    return b

files = {p: ast.parse(open(p).read()) for p in sorted(glob.glob(GLOB, recursive=True))}
helpers = []
for path, tree in files.items():
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        b = body(fn)
        if not 2 <= len(b) <= 3 or not isinstance(b[-1], ast.Return) or b[-1].value is None:
            continue
        size = sum(1 for s in b for _ in ast.walk(s))
        if size < MIN:
            continue
        wild = {a.arg for a in fn.args.args + fn.args.kwonlyargs} | assigned(b)
        pats = [norm(s, wild) for s in b[:-1]]
        last = norm(b[-1].value, wild)
        helpers.append((path, fn.name, fn.lineno, fn.end_lineno, pats, last, len(b), size))

for path, tree in files.items():
    for node in ast.walk(tree):
        for field in ('body', 'orelse', 'finalbody'):
            stmts = getattr(node, field, None)
            if not isinstance(stmts, list) or not stmts or not isinstance(stmts[0], ast.stmt):
                continue
            for hpath, name, start, end, pats, last, n, size in helpers:
                for i in range(len(stmts) - n + 1):
                    run = stmts[i:i + n]
                    if hpath == path and start <= run[0].lineno <= end:
                        continue
                    if not all(match(p, norm(s, set())) for p, s in zip(pats, run)):
                        continue
                    tail = run[-1]
                    value = getattr(tail, 'value', None)
                    if isinstance(tail, (ast.Return, ast.Assign, ast.Expr, ast.AnnAssign)) and value is not None \
                            and match(last, norm(value, set())):
                        print('%s:%d  %s (%s:%d, %d statements, %d nodes)'
                              % (path, run[0].lineno, name, hpath, start, n, size))
