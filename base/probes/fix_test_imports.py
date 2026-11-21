"""Fix a test file's imports after helpers move into test/__init__.py.

Run from the checkout's root over test files: names flake8 calls
undefined (F821) and test/__init__.py defines are added to the file's
"from . import" line (made if missing, wrapped at 79 columns, classes
first); names it calls unused (F401) are taken out of that line, out of
single-name "from mcomix import X" lines, and out of "from gi.repository
import" lines.  Prints what it did per file.
"""
import ast, re, subprocess, sys

init = ast.parse(open('test/__init__.py').read())
offered = {n.name for n in init.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
MC = 'from mc' + 'omix import '


def wrap(names):
    line = 'from . import ' + ', '.join(names)
    if len(line) <= 79:
        return line
    rows, row = [], 'from . import ('
    for i, w in enumerate(names):
        piece = w + (',' if i < len(names) - 1 else ')')
        if len(row) + len(piece) + (0 if row.endswith('(') else 1) > 79:
            rows.append(row.rstrip()); row = ' ' * 15 + piece
        else:
            row += ('' if row.endswith('(') else ' ') + piece
    rows.append(row)
    return '\n'.join(rows)


for p in sys.argv[1:]:
    out = subprocess.run([sys.executable, '-m', 'flake8', '--select=F401,F821', p],
                         capture_output=True, text=True).stdout
    missing = set(re.findall(r"F821 undefined name '(\w+)'", out)) & offered
    unused = set(re.findall(r"F401 '([\w.]+)' imported but unused", out))
    if not missing and not unused:
        continue
    s = open(p).read()
    for u in sorted(unused):
        if u.startswith('mcomix.') and u.count('.') == 1:
            line = MC + u.split('.')[1] + '\n'
            if s.count(line) == 1:
                s = s.replace(line, '')
                s = re.sub(r'\n\n\n\n+', '\n\n\n', s)
        if u.startswith('gi.repository.'):
            name = u.rsplit('.', 1)[1]
            m = re.search(r'^from gi\.repository import (.+)$', s, re.M)
            names = [n.strip() for n in m.group(1).split(',') if n.strip() != name]
            s = s[:m.start()] + 'from gi.repository import ' + ', '.join(names) + s[m.end():]
    rel_unused = {u[1:] for u in unused if u.startswith('.')}
    tree = ast.parse(s)
    nodes = [n for n in tree.body if isinstance(n, ast.ImportFrom) and n.level == 1 and n.module is None]
    lines = s.split('\n')
    if nodes:
        node = nodes[0]
        names = ({a.name + (' as ' + a.asname if a.asname else '') for a in node.names
                  if (a.asname or a.name) not in rel_unused} | missing)
        names = sorted(names, key=lambda n: (not n[0].isupper(), n))
        lines[node.lineno - 1:node.end_lineno] = [wrap(names)] if names else []
    elif missing:
        first = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        at = max(n.end_lineno for n in first if isinstance(n, ast.Import) or (n.module or '').split('.')[0] in ('gi', 'PIL')) if first else 0
        lines[at:at] = ['', wrap(sorted(missing, key=lambda n: (not n[0].isupper(), n)))]
    open(p, 'w').write('\n'.join(lines))
    print(p, 'added', sorted(missing), 'removed', sorted(unused))
