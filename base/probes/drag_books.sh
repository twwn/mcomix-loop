#!/bin/sh
# drag_books.sh <out dir>: FROM=shelf|library|own|self in the environment.
# Run inside `xvfb-run -d -s "-screen 0 1400x1000x24"` from REPO.
D=${1:?}
run() { ROLE=$1 python3 -m pytest -q -s -p no:cacheprovider -p no:warnings test/test_zz_drag_books.py > "$D/$1.txt" 2>&1; }
run sender &
S=$!
run receiver &
R=$!
xdotool search --sync --name '^probe-receiver$' >/dev/null
xdotool search --sync --name '^probe-sender$' >/dev/null
[ "$FROM" = library ] || [ "$FROM" = own ] && xdotool search --sync --name '^probe-library$' >/dev/null
xdotool sleep 2
place() { xdotool search --name "^probe-$1\$" windowmove "$2" "$3"; }
case $FROM in
library) place receiver 700 0; place sender 0 600; place library 0 0; X=1000;;
own) place receiver 700 600; place sender 700 0; place library 0 0; X=1000;;
self) place receiver 700 600; place sender 0 0; X=420;;
*) place receiver 700 0; place sender 0 0; X=1000;;
esac
xdotool sleep 2
import -window root "$D/before.png" 2>/dev/null
xdotool mousemove "${SX:-80}" "${SY:-140}" sleep 0.3 mousedown 1 sleep 0.2 mousemove_relative 12 8 sleep 0.2 mousemove_relative 30 10 sleep 0.2 mousemove 400 250 sleep 0.2 mousemove $X 300 sleep 0.3 mousemove_relative 8 4 sleep 0.3 mousemove_relative 4 4 sleep 0.5 mouseup 1
xdotool sleep 1
import -window root "$D/after.png" 2>/dev/null
wait $S; wait $R
grep -hE 'OPENED|SELECTED|Error|passed|failed' "$D/sender.txt" "$D/receiver.txt"
