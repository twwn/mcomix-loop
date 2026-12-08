"""A Bash command split as the shell runs it, for the guard's Python helpers.

    split_heredocs(raw)          -> (the command without heredoc bodies, the bodies)
    simple_commands(code, bodies) -> [(tokens, the heredoc fed to it or None)]

commit-subject.py reads a commit's message with these, python-imports.py the
code a Python run takes. Both run under `python3 -S`, with this file's folder
first on sys.path.
"""
import re
import shlex

HEREDOC = re.compile(r"(?<!<)<<(?!<)(-?)\s*(['\"]?)([A-Za-z_]\w*)\2")   # not a <<< here-string
SEPARATORS = {';', '&', '&&', '|', '||', '|&', ';;', '(', ')', '\n'}


def split_heredocs(raw):
    """(the command with every heredoc body taken out, the bodies in order)."""
    lines, code, bodies, i = raw.split('\n'), [], [], 0
    while i < len(lines):
        code.append(lines[i])
        ops = list(HEREDOC.finditer(lines[i]))
        i += 1
        for m in ops:
            body = []
            while i < len(lines):
                line = lines[i]
                i += 1
                if (line.lstrip('\t') if m.group(1) else line) == m.group(3):
                    break
                body.append(line)
            bodies.append('\n'.join(body) + '\n')
    return '\n'.join(code), bodies


def simple_commands(code, bodies):
    """[(tokens, its heredoc or None)], split at every separator; newlines outside quotes separate too.

    Raises ValueError for a quote left open."""
    lex = shlex.shlex(code, posix=True, punctuation_chars='();<>|&\n')
    lex.whitespace = ' \t\r'
    lex.whitespace_split = True
    out, cur, doc, n = [], [], None, 0
    for t in lex:
        if t in SEPARATORS:
            out.append((cur, doc))
            cur, doc = [], None
        elif t in ('<<', '<<-') or (t.startswith('<<') and t != '<<<' and set(t) <= set('<-')):
            doc = bodies[n] if n < len(bodies) else None
            n += 1
            cur.append(t)
        else:
            cur.append(t)
    out.append((cur, doc))
    return out
