"""clones.py [N] [MIN_NODES] [root]: runs of N consecutive statements written
out more than once under <root> (mcomix/ by default, every subfolder walked),
with local names, arguments and string/number constants normalised away and
attribute names kept, so that `os.replace(path, broken)` and
`os.replace(src, dst)` match. A run whose statements hold fewer than
MIN_NODES AST nodes in all is left out. Groups are printed most copies first,
those spanning files marked '*'. Pure ast; reads files, runs nothing."""
import ast
import collections
import pathlib
import sys

N = int(sys.argv[1]) if len(sys.argv) > 1 else 3
MIN_NODES = int(sys.argv[2]) if len(sys.argv) > 2 else 25
ROOT = pathlib.Path(sys.argv[3] if len(sys.argv) > 3 else 'mcomix')


class Normalise(ast.NodeTransformer):
    def visit_Name(self, node):
        return ast.copy_location(ast.Name(id='_', ctx=node.ctx), node)

    def visit_arg(self, node):
        node.arg = '_'
        node.annotation = None
        return node

    def visit_Constant(self, node):
        value = node.value
        if isinstance(value, str):
            value = 'S'
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            value = 0
        return ast.copy_location(ast.Constant(value=value), node)

    def visit_Expr(self, node):
        # A docstring or a bare string says nothing about what runs.
        if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            return ast.copy_location(ast.Pass(), node)
        return self.generic_visit(node)


def key(statement):
    import copy
    tree = Normalise().visit(copy.deepcopy(statement))
    return ast.dump(tree, annotate_fields=False)


groups = collections.defaultdict(list)
for path in sorted(ROOT.rglob('*.py')):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    for node in ast.walk(tree):
        for field in ('body', 'orelse', 'finalbody', 'handlers'):
            block = getattr(node, field, None)
            if not isinstance(block, list) or len(block) < N:
                continue
            if not all(isinstance(s, ast.stmt) for s in block):
                continue
            keys = [key(s) for s in block]
            sizes = [sum(1 for _ in ast.walk(s)) for s in block]
            for start in range(len(block) - N + 1):
                if sum(sizes[start:start + N]) < MIN_NODES:
                    continue
                if any(isinstance(s, ast.Pass) for s in block[start:start + N]):
                    continue
                groups[tuple(keys[start:start + N])].append(
                    (str(path), block[start].lineno, block[start + N - 1].end_lineno))

rows = []
for k, places in groups.items():
    places = sorted(set(places))
    if len(places) < 2:
        continue
    files = {p for p, _, _ in places}
    rows.append((len(places), len(files) > 1, places))
rows.sort(key=lambda r: (-r[0], not r[1]))
for count, spans, places in rows:
    print(('*' if spans else ' '), count, ' '.join(f'{p}:{a}-{b}' for p, a, b in places))
