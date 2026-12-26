#!/bin/sh
# Each mutation of archive_packer.py must fail at least one WebP test.
[ -f mcomix/constants.py ] || { echo "run it from the checkout" >&2; exit 1; }
# No .pyc of a mutant may stay in the checkout: one of the same size and second
# as the file put back would be loaded in its place.
export PYTHONDONTWRITEBYTECODE=1
F=mcomix/archive_packer.py
B=$(mktemp)
cp "$F" "$B"
run() {
    cp "$B" "$F"
    python3 -I - "$F" "$1" "$2" <<'EOF'
import sys
p, old, new = sys.argv[1:]
s = open(p).read()
assert s.count(old) == 1, old
open(p, 'w').write(s.replace(old, new))
EOF
    if env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -d -s "-screen 0 1280x1024x24" timeout -k 5 120 python3 -m pytest test/test_archive_packer.py -q -p no:cacheprovider -k Webp -x >/dev/null 2>&1; then
        echo "SURVIVED: $1"
    else
        echo "killed: $1"
    fi
}
run "exact=True," "exact=False,"
run "for key in ('icc_profile', 'exif')" "for key in ('exif',)"
run "                    self._rewrite_comic_info(*self._comic_info)" "                    pass"
run "webp_threads(paths), thread_name_prefix" "1, thread_name_prefix"
run "if depth > 8 or" "if"
run "if gamma is not None and" "if False and"
run "if getattr(picture, 'is_animated', False):" "if False:"
run "            raise ValueError('no smaller')" "            pass"
run "                raise ValueError('not the same pixels')" "                pass"
run "            if path in self._webps:
                name = os.path.splitext(name)[0] + extension" "            pass"
run "                shutil.rmtree(webp_directory, ignore_errors=True)" "                pass"
run "                self._files_written += 1

    def _rewrite" "                pass

    def _rewrite"
run "largest * _WEBP_BYTES_PER_PIXEL" "0"
cp "$B" "$F"
