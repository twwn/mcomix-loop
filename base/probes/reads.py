"""Whole-file reads written out by hand, and lists built only to be joined or counted."""
import ast, pathlib, sys
root = pathlib.Path(sys.argv[1])
reads, built = [], []
for path in sorted(list(root.glob('mcomix/**/*.py')) + list(root.glob('test/**/*.py'))):
    rel = path.relative_to(root)
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        # with open(...) as f: <one statement that calls f.read()>
        if isinstance(node, ast.With) and len(node.items) == 1 and len(node.body) == 1:
            item = node.items[0]
            call = item.context_expr
            if (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                    and call.func.id == 'open' and isinstance(item.optional_vars, ast.Name)):
                name = item.optional_vars.id
                body = ast.unparse(node.body[0])
                if body.endswith('%s.read()' % name) or ('%s.write(' % name in body and body.count('\n') == 0):
                    mode = [ast.unparse(a) for a in call.args[1:2]] + [ast.unparse(k.value) for k in call.keywords if k.arg == 'mode']
                    reads.append('%s:%d %s | %s' % (rel, node.lineno, mode, body[:70]))
        # name = [] ... for ...: name.append(...) ... then only ''.join(name) / len(name)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            for i, st in enumerate(body):
                if (isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                        and isinstance(st.value, ast.List) and not st.value.elts):
                    var = st.targets[0].id
                    if i + 1 < len(body) and isinstance(body[i + 1], ast.For):
                        loop = body[i + 1]
                        if (len(loop.body) == 1 and isinstance(loop.body[0], ast.Expr)
                                and isinstance(loop.body[0].value, ast.Call)
                                and ast.unparse(loop.body[0].value.func) == '%s.append' % var
                                and not loop.orelse):
                            uses = [n for n in ast.walk(node) if isinstance(n, ast.Name) and n.id == var]
                            built.append('%s:%d %s uses=%d' % (rel, st.lineno, var, len(uses)))
print('READS/WRITES in a one-statement with open():', len(reads))
print('\n'.join(reads))
print('LIST = []; for: LIST.append(x) (comprehension candidates):', len(built))
print('\n'.join(built))
