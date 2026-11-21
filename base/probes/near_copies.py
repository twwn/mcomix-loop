import ast, glob, collections, sys
W = int(sys.argv[1])
class N(ast.NodeTransformer):
    def visit_Name(s, n): return ast.copy_location(ast.Name(id='_', ctx=n.ctx), n)
    def visit_Constant(s, n): return ast.copy_location(ast.Constant(value=type(n.value).__name__), n)
seqs = collections.defaultdict(set)
for p in sorted(glob.glob(sys.argv[2] if len(sys.argv) > 2 else 'test/*.py', recursive=True)):
    t = ast.parse(open(p).read())
    for node in ast.walk(t):
        for field in ('body', 'orelse', 'finalbody'):
            b = getattr(node, field, None)
            if not isinstance(b, list) or len(b) < W: continue
            if not all(isinstance(x, ast.stmt) for x in b): continue
            dumps = [ast.dump(N().visit(ast.parse(ast.unparse(x)))) for x in b]
            for i in range(len(b) - W + 1):
                k = tuple(dumps[i:i+W])
                if sum(len(d) for d in k) < 400: continue
                seqs[k].add('%s:%d' % (p, b[i].lineno))
rep = {k: v for k, v in seqs.items() if len(v) > 1}
files = collections.Counter(p.split(':')[0] for v in rep.values() for p in v)
print('window', W, 'repeated sequences', len(rep), 'occurrences', sum(len(v) for v in rep.values()), 'files touched', len(files))
for k, v in sorted(rep.items(), key=lambda kv: -len(kv[1]))[:200]:
    print(len(v), sorted(v))
