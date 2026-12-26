"""random_mutants.py EXPORT OUT SECONDS SEED JOBS: breaks one random operator at a time, for that many seconds.
JOBS: a JSON file, {"path/of/module.py": ["test/test_module.py", ...]}. Prints the breaks that no test notices.
EXPORT is only read; OUT, a new folder, gets one copy for each of 8 processes. A change of SEED gives another sample.

Run it as any probe that imports MComix: sealed, under xvfb-run, inside a timeout of SECONDS and two minutes, for the
unbroken tests before and the last breaks after. It stops when the unbroken tests fail or none are found. A break
after which pytest answers anything but 0 or 1 (an import that raises, a crash) is neither noticed nor alive: it is
printed as NO VERDICT and counted apart. The test runs write no bytecode: a .pyc of the same size and second as the
file put back would be loaded in its place (mutants.py says more)."""
import ast
import json
import os
import queue
import random
import shutil
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SWAP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
        ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is,
        ast.And: ast.Or, ast.Or: ast.And, ast.Add: ast.Sub, ast.Sub: ast.Add}


class Break(ast.NodeTransformer):
    """Changes the operator number `at`; counts them all."""

    def __init__(self, at=-1):
        self.at, self.count, self.what = at, 0, ""

    def visit(self, node):
        self.generic_visit(node)
        op = node.ops[0] if isinstance(node, ast.Compare) else getattr(node, "op", None)
        if type(op) in SWAP or isinstance(node, ast.If):
            if self.count == self.at:
                self.what = f"{node.lineno}: {ast.unparse(node.test if isinstance(node, ast.If) else node)[:90]}"
                if isinstance(node, ast.If):
                    node.test = ast.UnaryOp(ast.Not(), node.test)
                elif isinstance(node, ast.Compare):
                    node.ops[0] = SWAP[type(op)]()
                else:
                    node.op = SWAP[type(op)]()
            self.count += 1
        return node


def broken(source, at=-1):
    """The module with that break, and the visitor. Only inside functions and classes: constants are read at import."""
    tree, breaker = ast.parse(source), Break(at)
    tree.body = [breaker.visit(n) if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else n for n in tree.body]
    return ast.unparse(ast.fix_missing_locations(tree)), breaker


export, out, seconds, seed = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
tests = json.loads(Path(sys.argv[5]).read_text())
sources = {name: (export / name).read_text(encoding="utf-8") for name in tests}
todo = [(name, i) for name, text in sources.items() for i in range(broken(text)[1].count)]
random.Random(seed).shuffle(todo)
free = queue.Queue()
for k in range(8):
    shutil.copytree(export, out / str(k), symlinks=True, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    free.put(out / str(k))
end, tried, lived = time.monotonic() + seconds, 0, 0
unclear = 0


def run_tests(copy, files):
    """pytest's exit code; a run that lasts a minute is killed with every process it started, and counts as failed."""
    run = subprocess.Popen([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *files], cwd=copy,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
                           env=os.environ | {"PYTHONDONTWRITEBYTECODE": "1"})
    try:
        return run.wait(timeout=60)
    except subprocess.TimeoutExpired:
        os.killpg(run.pid, signal.SIGKILL)
        run.wait()
        return 1


def try_one(job):
    global tried, lived, unclear
    if time.monotonic() > end:
        return
    name, i = job
    text, breaker = broken(sources[name], i)
    copy = free.get()
    try:
        (copy / name).write_text(text, encoding="utf-8")
        code = run_tests(copy, tests[name])
    finally:
        (copy / name).write_text(sources[name], encoding="utf-8")
        free.put(copy)
    tried += 1
    if code not in (0, 1):  # 2: an error at collection; negative: the signal that ended it
        unclear += 1
        print("NO VERDICT", name, breaker.what, "pytest answers", code, flush=True)
    if code == 0:
        lived += 1
        print("LIVES", name, breaker.what, flush=True)


for some in tests.values():  # red without a break: every break would count as noticed
    if code := run_tests(out / "0", some):
        sys.exit(f"{' '.join(some)}: pytest answers {code} on the unbroken tree")
with ThreadPoolExecutor(8) as pool:
    list(pool.map(try_one, todo))
print(f"{tried} of {len(todo)} tried, {lived} live, {unclear} without a verdict")
