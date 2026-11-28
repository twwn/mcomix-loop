"""Methods in mcomix/ whose name is used nowhere else in mcomix/ or test/:
not as an attribute, a name, nor inside a string."""
import ast
import collections
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
uses = collections.Counter()
defs = []
for path in list((root / 'mcomix').rglob('*.py')) + list((root / 'test').rglob('*.py')):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    in_program = path.parts[len(root.parts)] == 'mcomix'
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            uses[node.attr] += 1
        elif isinstance(node, ast.Name):
            uses[node.id] += 1
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            for word in node.value.replace('-', '_').split():
                uses[word.strip('\'"(),.:')] += 1
            uses[node.value] += 1
        elif isinstance(node, ast.ClassDef) and in_program:
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    defs.append((path, item.lineno, node.name, item.name))
for path, line, cls, name in defs:
    if name.startswith('__') or name.startswith('do_'):
        continue
    if uses[name] == 0:
        print(f'{path.relative_to(root)}:{line} {cls}.{name}')
