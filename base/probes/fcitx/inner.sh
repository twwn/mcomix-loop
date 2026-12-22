#!/bin/sh
# A private Fcitx 5, then the key-repeat probe, under Wayland (sway.cfg starts
# it) or, with PROBE_X11=1, under X11 (straight in xvfb-run and
# dbus-run-session). Runs in a tree that holds the probe as
# test/test_zz_keyrepeat.py. The technique "A Wayland compositor for a probe"
# has the whole command.
#   OUT              a folder under scratch: Fcitx's configuration, data and cache, its log, out.txt
#   PROBE_K          the tests to run (pytest -k)
#   PROBE_NO_FCITX=1 the control
: "${OUT:?a folder under scratch}"
# Never the session's own bus or compositor, where the desktop's fcitx5 lives.
case "$DBUS_SESSION_BUS_ADDRESS" in ""|*/run/user/*) echo "PROBE not a private bus"; exit 1 ;; esac
if [ -n "$PROBE_X11" ]; then
    set -- GTK_IM_MODULE="${PROBE_IM:-fcitx}"
else
    [ -n "$SWAYSOCK" ] || { echo "PROBE not in sway"; exit 1; }
    set -- -u DISPLAY GDK_BACKEND=wayland
fi
if [ -z "$PROBE_NO_FCITX" ]; then
    XDG_CONFIG_HOME=$OUT/config XDG_DATA_HOME=$OUT/data XDG_CACHE_HOME=$OUT/cache fcitx5 -d -r > "$OUT/fcitx.log" 2>&1
    gdbus wait --session --timeout 15 org.fcitx.Fcitx5 || echo "PROBE no fcitx on the bus"
fi
env "$@" python3 -m pytest -q -s -p no:cacheprovider test/test_zz_keyrepeat.py \
    -k "${PROBE_K:-png_list or png_pagedown}" 2>&1 | grep -aE '^\.?PROBE| passed| failed|rror'
[ -z "$PROBE_NO_FCITX" ] && fcitx5-remote -e
true
