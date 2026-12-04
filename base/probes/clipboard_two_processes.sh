#!/bin/sh
# Under one xvfb-run: a clipboard owner and a reader, in two processes.
F=${CLIP_FILE:?}
export NO_AT_BRIDGE=1 GTK_A11Y=none
python3 "$(dirname "$0")/clipboard_side.py" owner "$F" &
O=$!
sleep 1
python3 "$(dirname "$0")/clipboard_side.py" reader
wait $O
