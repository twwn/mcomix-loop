#!/bin/sh
D=${DND_DIR:?}
export PYTHONPATH=${PYTHONPATH:-$PWD} NO_AT_BRIDGE=1 GTK_A11Y=none
python3 "$(dirname "$0")/dnd_side.py" receiver "$D/page.png" > "$D/receiver.txt" 2>&1 &
R=$!
python3 "$(dirname "$0")/dnd_side.py" sender "$D/page.png" > "$D/sender.txt" 2>&1 &
S=$!
xdotool search --sync --name mcomix-dnd-receiver windowmove %1 500 0 >/dev/null
xdotool search --sync --name mcomix-dnd-sender windowmove %1 0 0 >/dev/null
xdotool sleep 1.5 mousemove 30 30 sleep 0.3 mousedown 1 sleep 0.2 mousemove 40 40 sleep 0.2 mousemove 120 60 sleep 0.2 mousemove 300 60 sleep 0.2 mousemove 520 30 sleep 0.3 mousemove 530 32 sleep 0.3 ${DND_SHIFT:+keydown shift} sleep 0.2 mousemove 532 34 sleep 0.5 mouseup 1 ${DND_SHIFT:+keyup shift} sleep 1
wait $R
sleep 1
kill $S 2>/dev/null
wait $S
