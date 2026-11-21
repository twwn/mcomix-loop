"""Runs of N consecutive statements written out in more than one place
in test/, as test_copies.py finds them at its MINIMUM_STEPS, at a lower
N.  Pure ast; run from the checkout: python3 step_runs.py 4"""
import ast
import collections
import os
import sys

steps = int(sys.argv[1])
places = collections.defaultdict(set)
folder = sys.argv[2] if len(sys.argv) > 2 else 'test'
for name in sorted(os.listdir(folder)):
    if not name.endswith('.py'):
        continue
    path = os.path.join(folder, name)
    tree = ast.parse(open(path, encoding='utf-8').read(), path)
    for node in ast.walk(tree):
        for field in ('body', 'orelse', 'finalbody'):
            block = getattr(node, field, None)
            if not isinstance(block, list) or len(block) < steps:
                continue
            dumps = [ast.dump(s) for s in block]
            for start in range(len(block) - steps + 1):
                run = block[start:start + steps]
                if all(isinstance(s, (ast.Import, ast.ImportFrom)) for s in run):
                    continue
                places[tuple(dumps[start:start + steps])].add(
                    '%s:%d' % (path, block[start].lineno))
copies = sorted((sorted(p) for p in places.values() if len(p) > 1),
                key=lambda p: -len(p))
print(len(copies), 'runs of', steps, 'written out more than once')
for p in copies:
    print(len(p), ' '.join(p[:6]))
