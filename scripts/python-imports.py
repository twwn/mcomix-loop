#!/usr/bin/env python3
"""Whether the Python a Bash command runs imports mcomix or the test package.

    python-imports.py code|script < command
    python-imports.py file <path>

Run by guard.sh only once its regex has found such an import in the
command's text or in the script it runs, to tell the import an interpreter
makes from the same words as data: a grep pattern, a test file a heredoc
writes, the text a replacement looks for.

  code     what a Python run takes as its program: each -c script, and each
           heredoc or here-string fed to a python that names no script or
           module
  script   for a script the same command writes before running it: all of
           the above, and every heredoc in the command
  file     a script that is there already

Exit 0 when one of them imports mcomix or test (an import statement, or
__import__, import_module, run_module, exec, eval or compile given such a
name or such code), 1 when none does. Code that does not parse is judged by
guard.sh's regex alone; a command shlex cannot split, or a file that cannot
be read, exits 2, which the guard takes as an import, as it did before this
helper.
"""
import ast
import os
import re
import sys

from shellwords import simple_commands, split_heredocs

PACKAGES = {'mcomix', 'test'}
# guard.sh's re_imports, for code that does not parse
IMPORTS = re.compile(r"""(^|[^A-Za-z0-9_.])(import|from)\s+(mcomix|test)([.\s,;"']|$)"""
                     r"""|(import_module|__import__)\(["'](mcomix|test)""", re.M)
PYTHON = re.compile(r'python(\d+(\.\d+)?)?$')
SHELLS = {'sh', 'bash', 'dash', 'zsh'}
# Commands that run the command after them, and their options that take a value.
WRAPPERS = {
    'env': {'-u', '--unset', '-C', '--chdir', '-S', '--split-string'},
    'nice': {'-n', '--adjustment'},
    'timeout': {'-k', '--kill-after', '-s', '--signal'},
    'xvfb-run': {'-n', '--server-num', '-s', '--server-args', '-e', '--error-file',
                 '-f', '--auth-file', '-p', '--xauth-protocol', '-w', '--wait'},
    'stdbuf': {'-i', '-o', '-e'},
    'nohup': set(), 'exec': set(), 'command': set(), 'time': set(),
    'dbus-run-session': {'--config-file', '--dbus-daemon'},
}
REDIRECTS = {'<', '>', '>>', '>|', '&>', '&>>', '<>', '>&', '<&'}


def imports(code):
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return bool(IMPORTS.search(code))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            if any(a.name.split('.')[0] in PACKAGES for a in node.names):
                return True
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module and node.module.split('.')[0] in PACKAGES:
                return True
        elif isinstance(node, ast.Call) and node.args:
            f = node.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ''
            arg = node.args[0]
            if not (isinstance(arg, ast.Constant) and isinstance(arg.value, str)):
                continue
            if name in ('__import__', 'import_module', 'run_module') and arg.value.split('.')[0] in PACKAGES:
                return True
            if name in ('exec', 'eval', 'compile') and imports(arg.value):
                return True
    return False


def command_word(words):
    """The index of the word that runs, past assignments and wrappers."""
    i = 0
    while i < len(words):
        w = words[i]
        if re.match(r'[A-Za-z_]\w*=', w):
            i += 1
            continue
        opts = WRAPPERS.get(os.path.basename(w))
        if opts is None:
            return i
        i += 1
        while i < len(words) and words[i].startswith('-'):
            i += 2 if words[i] in opts else 1
        if os.path.basename(w) == 'timeout' and i < len(words) and re.match(r'[0-9.]+[smhd]?$', words[i]):
            i += 1
    return i


def programs(words, doc):
    """The code a python run takes as its program, or that a shell's -c runs; [] for a script or -m."""
    i = command_word(words)
    if i >= len(words):
        return []
    name, args = os.path.basename(words[i]), words[i + 1:]
    if name in SHELLS:
        for k, a in enumerate(args):
            if re.match(r'-[A-Za-z]*c[A-Za-z]*$', a) and k + 1 < len(args):
                return [c for toks, d in commands_in(args[k + 1]) for c in programs(toks, d)]
        return []
    if not PYTHON.match(name):
        return []
    stdin, k = [], 0
    while k < len(args):
        a = args[k]
        if a in REDIRECTS or a.isdigit() and k + 1 < len(args) and args[k + 1] in REDIRECTS:
            k += 1 if a.isdigit() else 2
            continue
        if a == '<<<' and k + 1 < len(args):
            stdin.append(args[k + 1])
            k += 2
            continue
        if a in ('<<', '<<-'):
            if doc is not None:
                stdin.append(doc)
            k += 2          # the delimiter
            continue
        if a == '-':
            k += 1
            continue
        if a == '--' or not a.startswith('-'):
            return []       # a script: guard.sh reads it
        if a.startswith('--'):
            k += 1
            continue
        for j, ch in enumerate(a[1:], 1):
            if ch == 'c':
                code = a[j + 1:] or (args[k + 1] if k + 1 < len(args) else '')
                return [code]
            if ch == 'm':
                return []   # a module: guard.sh judges it by its name
            if ch in 'WX':
                if not a[j + 1:]:
                    k += 1
                break
        k += 1
    return stdin


def commands_in(raw):
    code, bodies = split_heredocs(raw)
    return simple_commands(code, bodies)


def main():
    mode = sys.argv[1]
    if mode == 'file':
        try:
            with open(sys.argv[2], encoding='utf-8', errors='replace') as f:
                return 0 if imports(f.read()) else 1
        except OSError:
            return 2
    raw = sys.stdin.read()
    try:
        commands = commands_in(raw)
    except ValueError:      # a quote left open: nothing can be told
        return 2
    chunks = [c for toks, doc in commands for c in programs(toks, doc)]
    if mode == 'script':
        chunks += split_heredocs(raw)[1]
    return 0 if any(imports(c) for c in chunks) else 1


if __name__ == '__main__':
    sys.exit(main())
