"""Lines written since a commit that a covered run of the suite did not run.

usage, from the checkout: python3 -I new_missed.py <commit> <cov.txt>
<cov.txt> is the output of pytest --cov-report=term-missing:skip-covered.
"""
import re
import subprocess
import sys

since, report = sys.argv[1:]
diff = subprocess.run(['git', 'diff', '-U0', since + '..HEAD', '--', 'mcomix/*.py'],
                      capture_output=True, text=True, check=True).stdout
new = {}
for line in diff.splitlines():
    if line.startswith('+++ b/'):
        path = line[6:]
    hunk = re.match(r'@@ -\S+ \+(\d+)(?:,(\d+))?', line)
    if hunk:
        first, count = int(hunk[1]), int(hunk[2] or 1)
        new.setdefault(path, set()).update(range(first, first + count))
for line in open(report, encoding='utf-8'):
    row = re.match(r'(mcomix/\S+)\s+\d+\s+\d+\s+\d+%\s+(.*)', line)
    if not row or row[1] not in new:
        continue
    source = open(row[1], encoding='utf-8').read().split('\n')
    for first, last in re.findall(r'(\d+)(?:-(\d+))?', row[2]):
        for number in range(int(first), int(last or first) + 1):
            if number in new[row[1]]:
                print(f'{row[1]}:{number}: {source[number - 1].strip()}')
