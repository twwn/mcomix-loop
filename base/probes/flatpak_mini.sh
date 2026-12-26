#!/bin/bash
# What a Python snippet sees inside a Flatpak sandbox that has the manifest's
# own finish-args, without the GNOME runtime: a runtime of the host's python3
# (no gi, so only modules without it; constants.py is an empty stand-in) in a
# Flatpak folder of its own.  Nothing of the user's Flatpak is touched.
#
#   sealed.sh env -u DISPLAY -u WAYLAND_DISPLAY timeout -k 5 120 \
#       flatpak_mini.sh <REPO> <new work folder> <check.py> [args...]
#
# DROP=<word> leaves out the finish-args holding the word.
set -e
repo=$1 work=$2 check=$3; shift 3
[ ! -e "$work" ] || { echo "$work exists" >&2; exit 2; }
mkdir -p "$work"/rt/{files,var,usr/bin,usr/lib} "$work"/app/{var,files/lib/check/mcomix} "$work/home"
usr=$work/rt/usr
cp "$(readlink -f /usr/bin/python3)" "$usr/bin/python3"
cp /usr/bin/bash /usr/bin/ls /usr/bin/cat "$usr/bin/"
ln -s bash "$usr/bin/sh"
ln -s lib "$usr/lib64"
std=$(python3 -c 'import sysconfig; print(sysconfig.get_path("stdlib"))')
rsync -a --no-owner --no-group --exclude site-packages --exclude test --exclude __pycache__ --exclude 'config-*' "$std" "$usr/lib/"
for b in "$usr"/bin/* "$std"/lib-dynload/*.so; do ldd "$b" | grep -o '/[^ ]*'; done | sort -u |
    while read -r l; do cp -Ln "$l" "$usr/lib/" 2>/dev/null || true; done
printf '[Runtime]\nname=org.example.Mini\nruntime=org.example.Mini/x86_64/1\nsdk=org.example.Mini/x86_64/1\n' > "$work/rt/metadata"
printf '[Application]\nname=org.example.Check\nruntime=org.example.Mini/x86_64/1\nsdk=org.example.Mini/x86_64/1\ncommand=python3\n' > "$work/app/metadata"
cp "$repo/mcomix/__init__.py" "$repo/mcomix/portability.py" "$work/app/files/lib/check/mcomix/"
: > "$work/app/files/lib/check/mcomix/constants.py"
cp "$check" "$work/app/files/lib/check/check.py"
mapfile -t args < <(sed -n '/^finish-args:/,/^[a-z]/s/^  - \(--[^ ]*\).*/\1/p' "$repo/flatpak/io.github.twwn.mcomix.yml" |
    if [ -n "${DROP:-}" ]; then grep -v -- "$DROP"; else cat; fi)
export FLATPAK_USER_DIR=$work/user HOME=$work/home XDG_DATA_HOME=$work/home/share \
    XDG_CONFIG_HOME=$work/home/config XDG_CACHE_HOME=$work/home/cache \
    DBUS_SESSION_BUS_ADDRESS=unix:path=/nonexistent
flatpak build-export -r --disable-sandbox "$work/repo" "$work/rt" 1 >/dev/null
flatpak build-finish "$work/app" "${args[@]}" >/dev/null
flatpak build-export --disable-sandbox "$work/repo" "$work/app" 1 >/dev/null
flatpak --user remote-add --no-gpg-verify local "$work/repo"
flatpak --user install -y --noninteractive local org.example.Check >/dev/null
flatpak --user run --nosocket=wayland --nosocket=x11 --nosocket=fallback-x11 --no-session-bus \
    org.example.Check /app/lib/check/check.py "$@"
