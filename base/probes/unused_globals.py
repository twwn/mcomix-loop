import ast, glob, os, re
files = sorted(glob.glob('mcomix/**/*.py', recursive=True))
others = {p: open(p).read() for p in files + sorted(glob.glob('test/**/*.py', recursive=True))}
for path in files:
    text = others[path]
    tree = ast.parse(text)
    mod = os.path.splitext(os.path.basename(path))[0]
    for node in tree.body:
        targets = []
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, ast.AnnAssign):
            targets = [node.target]
        for t in targets:
            if not isinstance(t, ast.Name) or t.id.startswith('__'):
                continue
            # Loads of the bare name in its own module, outside attributes.
            own = sum(1 for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == t.id and isinstance(n.ctx, ast.Load))
            own += sum(1 for n in ast.walk(tree) if isinstance(n, ast.Global) and t.id in n.names) * 0
            pat = re.compile(r'\b%s\.%s\b|import [^\n]*\b%s\b' % (re.escape(mod), re.escape(t.id), re.escape(t.id)))
            outside = sum(len(pat.findall(s)) for p, s in others.items() if p != path)
            if own == 0 and outside == 0:
                print('%s:%d %s' % (path, node.lineno, t.id))
