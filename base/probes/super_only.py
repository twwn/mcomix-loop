"""Methods whose whole body (docstring aside) is a call of the same method
on super() with the same arguments: overrides that change nothing.
Run from the checkout's root; prints file:line class.method."""
import ast, glob, sys
folders = sys.argv[1:] or ['mcomix', 'test']
for folder in folders:
    for p in sorted(glob.glob(folder + '/**/*.py', recursive=True)):
        t = ast.parse(open(p).read())
        for c in ast.walk(t):
            if not isinstance(c, ast.ClassDef):
                continue
            for f in c.body:
                if not isinstance(f, ast.FunctionDef):
                    continue
                body = [s for s in f.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
                if len(body) != 1:
                    continue
                s = body[0]
                v = s.value if isinstance(s, (ast.Expr, ast.Return)) else None
                if not (isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute)
                        and v.func.attr == f.name and isinstance(v.func.value, ast.Call)
                        and isinstance(v.func.value.func, ast.Name) and v.func.value.func.id == 'super'
                        and not v.func.value.args):
                    continue
                params = [a.arg for a in f.args.posonlyargs + f.args.args][1:]
                passed = [a.id for a in v.args if isinstance(a, ast.Name)]
                if len(passed) != len(v.args) or passed != params:
                    continue
                if f.args.vararg or f.args.kwarg or f.args.kwonlyargs or v.keywords or f.decorator_list:
                    continue
                if f.args.defaults:
                    print('%s:%d %s.%s (has defaults)' % (p, f.lineno, c.name, f.name))
                    continue
                print('%s:%d %s.%s' % (p, f.lineno, c.name, f.name))
