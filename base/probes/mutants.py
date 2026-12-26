"""mutants.py <tree> <mutants.json> [lo hi]: hand mutants, one at a time.

<tree> is a copy of the checkout (at least mcomix/, test/ and pyproject.toml),
never the checkout itself. <mutants.json> is a list of objects
{"file": "mcomix/x.py", "old": "...", "new": "...", "tests": ["test/test_x.py"]},
"old" occurring exactly once in the file. For each mutant from index lo up to
hi (all by default) it writes the change, runs the mutant's test files from
<tree> with `python3 -m pytest -x`, and puts the file back. One line per
mutant: index, file, the old text, and pytest's last line, TIMEOUT, or
NOT UNIQUE <count>.

The original of a file being mutated waits beside it as <file>.mutant-orig
until it is back, and every run starts by putting back any it finds: a slice
the outer timeout killed once left its mutant in place, and the next slice
ran on that tree. Each test run gets PER_RUN seconds, its whole process group
killed after; choose slices that fit the outer timeout.

Nothing here may leave bytecode in <tree>. Python takes a .pyc for current when
the source's time in whole seconds and its size match, and a file put back has
the second of its mutant: a mutant of the same size (`+` for `-`) would stay in
force for every later mutant in another file. So the __pycache__ folders are
removed at the start, and the test runs write none.

Run it as any probe that imports MComix: sealed, under xvfb-run, inside
timeout. Pure stdlib; it imports nothing of MComix itself."""
import json
import os
import pathlib
import shutil
import signal
import subprocess
import sys

PER_RUN = int(os.environ.get('PER_RUN', '50'))
WORKERS = os.environ.get('WORKERS', '4')

tree = pathlib.Path(sys.argv[1]).resolve()
mutants = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding='utf-8'))
lo = int(sys.argv[3]) if len(sys.argv) > 3 else 0
hi = int(sys.argv[4]) if len(sys.argv) > 4 else len(mutants)
if not (tree / 'mcomix').is_dir() or (tree / '.git').exists():
    sys.exit(f'{tree}: not a copy of the checkout (no mcomix/, or a .git there)')

for left in tree.rglob('*.mutant-orig'):
    os.replace(left, left.with_name(left.name[:-len('.mutant-orig')]))
    print('put back', left.relative_to(tree), flush=True)

for cache in list(tree.rglob('__pycache__')):
    shutil.rmtree(cache)

for i in range(lo, min(hi, len(mutants))):
    m = mutants[i]
    path = tree / m['file']
    orig = path.read_text(encoding='utf-8')
    found = orig.count(m['old'])
    label = f"{i} {m['file'].rsplit('/', 1)[-1]} {m['old'].strip()[:50]!r}"
    if found != 1:
        print(label, '-> NOT UNIQUE', found, flush=True)
        continue
    backup = path.with_name(path.name + '.mutant-orig')
    backup.write_text(orig, encoding='utf-8')
    try:
        path.write_text(orig.replace(m['old'], m['new']), encoding='utf-8')
        run = subprocess.Popen(
            [sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider',
             '-n', WORKERS, '-x', *m['tests']],
            cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            start_new_session=True,
            env=os.environ | {'PYTHONDONTWRITEBYTECODE': '1'})
        try:
            out, _ = run.communicate(timeout=PER_RUN)
            lines = out.strip().splitlines()
            last = lines[-1] if lines else f'exit {run.returncode}, no output'
        except subprocess.TimeoutExpired:
            os.killpg(run.pid, signal.SIGKILL)
            run.communicate()
            last = 'TIMEOUT'
    finally:
        os.replace(backup, path)
    print(label, '->', last[:100], flush=True)
