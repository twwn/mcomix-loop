#!/bin/sh
# try.sh <checkout> <close|quit>: run start.py in a home of its own (inside the seal)
H=$(mktemp -d /tmp/h106.XXXXXX)
trap 'rm -rf "${H:?}"' EXIT
export HOME=$H XDG_CONFIG_HOME=$H/c XDG_DATA_HOME=$H/d XDG_CACHE_HOME=$H/k XDG_STATE_HOME=$H/s
export DBUS_SESSION_BUS_ADDRESS=disabled: GSK_RENDERER=cairo PYTHONPATH=$1
python3 "$(dirname "$0")/start.py" "$1" "$2" > $H/out 2>&1; echo "status $?"; grep -v Warning $H/out | tail -${LINES_OUT:-6}
