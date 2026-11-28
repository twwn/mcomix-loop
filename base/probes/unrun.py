"""List functions in mcomix/ whose body the covered run never entered."""
import ast
import json
import sys

data = json.load(open(sys.argv[1]))
for path, info in sorted(data['files'].items()):
    executed = set(info['executed_lines'])
    missing = set(info['missing_lines'])
    tree = ast.parse(open(path).read())
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        body = [n for n in node.body
                if not (isinstance(n, ast.Expr)
                        and isinstance(n.value, ast.Constant))]
        if not body:
            continue
        lines = {n.lineno for n in body}
        if lines & executed or not lines & missing:
            continue
        size = node.end_lineno - node.lineno + 1
        print(f'{path}:{node.lineno} {node.name} ({size} lines)')
