#!/bin/sh
# Each replacement of the page remove_pages() shows must fail the test.
[ -f mcomix/constants.py ] || { echo "run it from the checkout" >&2; exit 1; }
# No .pyc of a mutant may stay in the checkout: one of the same size and second
# as the file put back would be loaded in its place.
export PYTHONDONTWRITEBYTECODE=1
P=$(mktemp -d)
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
