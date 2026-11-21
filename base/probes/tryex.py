"""Group try/except statements in mcomix/ and test/ by shape."""
import ast, collections, pathlib, sys
root = pathlib.Path(sys.argv[1])
whole = collections.defaultdict(list)
handlers = collections.defaultdict(list)
suppress = []
for path in sorted(list(root.glob('mcomix/**/*.py')) + list(root.glob('test/**/*.py'))):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if not isinstance(node, ast.Try):
            continue
        where = '%s:%d' % (path.relative_to(root), node.lineno)
        whole[ast.dump(ast.Module(body=[node], type_ignores=[]))].append(where)
        for h in node.handlers:
            key = (ast.dump(h.type) if h.type else '', ast.dump(ast.Module(body=h.body, type_ignores=[])))
            handlers[key].append(where)
        if (len(node.handlers) == 1 and not node.orelse and not node.finalbody
                and len(node.handlers[0].body) == 1
                and isinstance(node.handlers[0].body[0], ast.Pass)):
            suppress.append((where, len(node.body)))
print('WHOLE copies:')
for k, v in whole.items():
    if len(v) > 1:
        print(len(v), v)
print('HANDLER shapes, 3+ places, body > 1 statement or not pass:')
for (t, b), v in sorted(handlers.items(), key=lambda kv: -len(kv[1])):
    if len(v) >= 3 and 'Pass()' not in b:
        print(len(v), ast.unparse(ast.parse(b).body) if False else '', t[:60], '|', b[:140], v[:8])
print('try/except X: pass:', len(suppress), 'single-statement bodies:', sum(1 for w, n in suppress if n == 1))
