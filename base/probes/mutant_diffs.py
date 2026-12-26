"""mutant_diffs.py EXPORT FILE SURVIVORS: the changed lines of each survivor, read from mutmut 3.4's
EXPORT/mutants/FILE (FILE as under paths_to_mutate, e.g. mcomix/tools.py); SURVIVORS is the
output of `mutmut results`. One line per survivor: function, mutant number, - old || + new.

`mutmut show` parses the whole file at each call; this does it once. Pure stdlib, imports nothing of MComix."""
import ast
import difflib
import sys
from pathlib import Path

export, relative, survivors = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
src = (export / "mutants" / relative).read_text(encoding="utf-8")
lines = src.splitlines()
bodies = {}  # mangled name -> source lines; methods sit in their class as xǁClassǁmethod__mutmut_N
tree = ast.parse(src)
for node in [*tree.body, *(n for c in tree.body if isinstance(c, ast.ClassDef) for n in c.body)]:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and "__mutmut_" in node.name:
        bodies[node.name] = lines[node.lineno:node.end_lineno]  # without the def line
for line in survivors.read_text(encoding="utf-8").splitlines():
    if ": survived" not in line:
        continue
    name = line.split(":")[0].strip().rsplit(".", 1)[1]  # pkg.module.x_f__mutmut_3 -> x_f__mutmut_3
    base, number = name.rsplit("__mutmut_", 1)
    orig, mutant = bodies.get(base + "__mutmut_orig"), bodies.get(name)
    if orig is None or mutant is None:
        print(f"{name}: not found")
        continue
    changed = [d.strip() for d in difflib.unified_diff(orig, mutant, lineterm="", n=0)
               if d[:1] in "+-" and d[:3] not in ("+++", "---")]
    label = base.removeprefix("x_") if base.startswith("x_") else base.removeprefix("xǁ").replace("ǁ", ".")
    print(f"{label} {number}: {' || '.join(changed)[:300]}")
