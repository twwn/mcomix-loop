"""Runs of N consecutive statements (stripped lines, blanks and comments
dropped) that appear in more than one place under the given folders.
Usage: python3 dup_runs.py N folder... ; prints count, places, the run."""
import collections, os, sys
n = int(sys.argv[1])
seen = collections.defaultdict(list)
for top in sys.argv[2:]:
    for folder, _, files in os.walk(top):
        if '/tmp' in folder or '/files' in folder:
            continue
        for name in sorted(files):
            if not name.endswith('.py'):
                continue
            path = os.path.join(folder, name)
            rows = []
            for number, line in enumerate(open(path, encoding='utf-8'), 1):
                text = line.strip()
                if text and not text.startswith('#') and not text.startswith(('"""', "'''")):
                    rows.append((number, text))
            for i in range(len(rows) - n + 1):
                run = tuple(t for _, t in rows[i:i + n])
                if sum(len(t) for t in run) < 25 * n:
                    continue
                if any(t.startswith(('def ', 'class ', '@')) for t in run[1:]):
                    continue
                seen[run].append('%s:%d' % (path, rows[i][0]))
groups = sorted(((len(v), v, k) for k, v in seen.items() if len(v) > 1), reverse=True)
for count, places, run in groups[:int(os.environ.get('TOP', '40'))]:
    print(count, ' '.join(places[:6]) + (' ...' if count > 6 else ''))
    for t in run:
        print('    ' + t)
