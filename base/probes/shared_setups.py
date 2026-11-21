"""List set-up statements that several classes of one test file share.

For each test file given (default: every test/test_*.py), take each
class's setUp that opens with super().setUp(), and group the classes by
the statement that follows it (ast.unparse).  Print every group of at
least MIN classes (env MIN, default 3) with the classes' names, their
bases, and the tearDown each has, so a base class that would do both can
be judged at a glance.  Run from the checkout's root.
"""
import ast
import collections
import glob
import os
import sys

MIN = int(os.environ.get('MIN', '3'))
paths = sys.argv[1:] or sorted(glob.glob('test/test_*.py'))
for path in paths:
    with open(path, encoding='utf-8') as fp:
        tree = ast.parse(fp.read())
    groups = collections.defaultdict(list)
    for cls in ast.walk(tree):
        if not isinstance(cls, ast.ClassDef):
            continue
        methods = {f.name: f for f in cls.body
                   if isinstance(f, ast.FunctionDef)}
        set_up = methods.get('setUp')
        if set_up is None or len(set_up.body) < 2:
            continue
        if ast.unparse(set_up.body[0]) != 'super().setUp()':
            continue
        tear_down = methods.get('tearDown')
        groups[ast.unparse(set_up.body[1])].append((
            cls.name, cls.lineno,
            ','.join(ast.unparse(b) for b in cls.bases),
            ' | '.join(ast.unparse(s) for s in tear_down.body)
            if tear_down else '-'))
    for statement, members in sorted(groups.items(),
                                     key=lambda item: -len(item[1])):
        if len(members) < MIN:
            continue
        print('%s: %d classes: %s' % (path, len(members),
                                      statement.replace('\n', ' ')[:100]))
        for name, line, bases, down in members:
            print('    %s:%d (%s) tearDown: %s' % (name, line, bases,
                                                   down[:90]))
