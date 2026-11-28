#!/bin/sh
# Each replacement of the page remove_pages() shows must fail the test.
cd /tmp/mcomix-git || exit 1
P=/tmp/claude-1000/-tmp-mcomix-git/1950fe01-06ea-47b2-9a79-9226681a220e/scratchpad
F=mcomix/file_actions.py
cp "$F" "$P/fa.bak"
check() {
    env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -d -s "-screen 0 1280x1024x24" \
        timeout -k 5 120 python3 -m pytest test/test_main_window.py -q \
        -p no:cacheprovider -k every_page_that_is_picked_out > "$P/min.log" 2>&1
    echo "$1: $(tail -1 "$P/min.log")"
}
check original
for m in 'max(*going, len(listing))' 'len(listing)' 'min(going)'; do
    cp "$P/fa.bak" "$F"
    timeout -k 5 20 python3 -I - "$F" "$m" <<'EOF'
import sys
p, new = sys.argv[1:]
s = open(p).read()
old = 'min(*going, len(listing))'
assert s.count(old) == 1
open(p, 'w').write(s.replace(old, new))
EOF
    check "$m"
done
cp "$P/fa.bak" "$F"
