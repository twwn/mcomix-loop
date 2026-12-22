#!/bin/sh
# Bisect the warm library start between a good and a bad commit, over the
# commits that touch the library's start, each measured in an export.
# Run sealed, from the checkout.  Usage: bisect.sh <good> <bad>
set -u
REPO=$PWD
STATE=$(cd "$(dirname "$0")/.." && pwd)
X=$STATE/scratch/bisect
PROBE=$STATE/probes/bench_shelf_covers.py
BOOKS_DIR=${BOOKS_DIR:?set BOOKS_DIR to a folder of books for the probe}
revs=$(git -C $REPO rev-list --reverse "$1..$2" -- mcomix/library mcomix/thumbnail_list.py mcomix/sorting.py mcomix/tools.py mcomix/thumbnail_tools.py mcomix/main.py)
set -- $revs
lo=0; hi=$#
measure() {
    rev=$1
    rm -rf "$X/tree"; mkdir -p "$X/tree"
    git -C $REPO archive "$rev" | tar -x -C "$X/tree"
    cp $PROBE "$X/tree/"
    (cd "$X/tree" && env -u WAYLAND_DISPLAY BOOKS=2000 RUNS=2 BOOKS_DIR=$BOOKS_DIR GDK_BACKEND=x11 xvfb-run -d -s "-screen 0 1280x1024x24" timeout -k 5 100 python3 bench_shelf_covers.py > "$X/$rev.txt" 2>&1)
    grep -E '^warm' "$X/$rev.txt" | sed 's/.*first cover *\([0-9]*\).*/\1/' | sort -n | head -1
}
# revs[i] for 1-based i: the bad end is revs[hi]; find the first i whose first cover is slow.
while [ $((hi - lo)) -gt 1 ]; do
    mid=$(( (lo + hi) / 2 ))
    rev=$(eval echo \${$mid})
    ms=$(measure $rev)
    echo "$(git -C $REPO log -1 --format='%h %s' $rev) : first cover ${ms:-?} ms"
    if [ -n "$ms" ] && [ "$ms" -lt 95 ]; then lo=$mid; else hi=$mid; fi
done
rev=$(eval echo \${$hi})
echo "FIRST SLOW: $(git -C $REPO log -1 --format='%h %ad %s' --date=short $rev)"
