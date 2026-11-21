import ast, glob
hits = []
def src(n): return ast.unparse(n)
for p in sorted(glob.glob('mcomix/**/*.py', recursive=True) + glob.glob('test/**/*.py', recursive=True)):
    tree = ast.parse(open(p, encoding='utf-8').read(), p)
    for n in ast.walk(tree):
        # isinstance(x, A) or isinstance(x, B)
        if isinstance(n, ast.BoolOp) and isinstance(n.op, ast.Or):
            subj = [src(v.args[0]) for v in n.values if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == 'isinstance']
            if len(subj) >= 2 and len(set(subj)) < len(subj):
                hits.append((p, n.lineno, 'isinstance or-chain'))
            eqs = [src(v.left) for v in n.values if isinstance(v, ast.Compare) and len(v.ops) == 1 and isinstance(v.ops[0], ast.Eq)]
            if len(eqs) >= 3 and len(set(eqs)) < len(eqs):
                hits.append((p, n.lineno, '== or-chain'))
        # if k in d: ... d[k]
        if isinstance(n, ast.If) and isinstance(n.test, ast.Compare) and len(n.test.ops) == 1 and isinstance(n.test.ops[0], ast.In):
            k, d = src(n.test.left), src(n.test.comparators[0])
            for m in ast.walk(ast.Module(body=n.body, type_ignores=[])):
                if isinstance(m, ast.Subscript) and isinstance(m.ctx, ast.Load) and src(m.value) == d and src(m.slice) == k:
                    hits.append((p, n.lineno, 'in-then-subscript %s[%s]' % (d, k))); break
        # not x in y / type(x) == T
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not) and isinstance(n.operand, ast.Compare) and isinstance(n.operand.ops[0], ast.In):
            hits.append((p, n.lineno, 'not x in y'))
        if isinstance(n, ast.Compare) and isinstance(n.left, ast.Call) and isinstance(n.left.func, ast.Name) and n.left.func.id == 'type' and isinstance(n.ops[0], (ast.Eq, ast.Is)):
            hits.append((p, n.lineno, 'type() =='))
        # x.get(k) is None then x[k]? skip; dict(k=v) fine. range(len(x)) loops using x[i] only
        if isinstance(n, ast.For) and isinstance(n.iter, ast.Call) and isinstance(n.iter.func, ast.Name) and n.iter.func.id == 'range' and len(n.iter.args) == 1 and isinstance(n.iter.args[0], ast.Call) and getattr(n.iter.args[0].func, 'id', '') == 'len' and isinstance(n.target, ast.Name):
            seq = src(n.iter.args[0].args[0]); i = n.target.id
            uses = [m for m in ast.walk(ast.Module(body=n.body, type_ignores=[])) if isinstance(m, ast.Name) and m.id == i]
            subs = [m for m in ast.walk(ast.Module(body=n.body, type_ignores=[])) if isinstance(m, ast.Subscript) and src(m.value) == seq and src(m.slice) == i]
            if uses and len(uses) == len(subs):
                hits.append((p, n.lineno, 'range(len()) only indexing %s' % seq))
for h in hits: print('%s:%d %s' % h)
print(len(hits), 'hits')
