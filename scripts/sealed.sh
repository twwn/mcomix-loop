#!/usr/bin/env bash
# Runs "$@" with the user's real MComix folders hidden behind empty ones:
#
#   sealed.sh env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -d ... timeout -k 5 60 python3 -m pytest ...
#
# Every run of the code under test goes through it: the suite (gates.sh), a
# probe, mutmut, Wine. MComix finds its folders from Python, where the guard,
# which reads command text, cannot see: on 2026-12-03 tests that the loop
# wrote and ran replaced the user's bookmarks. Inside, the data,
# configuration and cache folders of MComix (the XDG defaults under the
# real home, and under XDG_*_HOME where those are set), the thumbnail cache
# and the Flatpak's folders are empty tmpfs mounts that vanish with the run,
# and recently-used.xbel reads as empty and cannot be replaced. Everything
# else is the machine as it is: one mount namespace from bubblewrap, nothing
# else unshared.
#
# A data folder that does not exist yet is hidden too: bubblewrap creates the
# empty directory as the mount point, so that nothing the run writes there
# reaches the disk. An XDG_*_HOME under the skill's directory or the export
# directory is a decoy the loop set up, not the user's, and stays visible.
#
# Without bwrap it refuses to run (exit 2). Self-test:
#   sealed.sh sh -c 'ls -A ~/.local/share/mcomix | wc -l'       # 0

set -u
case "$0" in */*) . "${0%/*}/paths.sh" ;; *) . ./paths.sh ;; esac
[ $# -gt 0 ] || { echo "usage: sealed.sh <command> [args...]" >&2; exit 2; }
command -v bwrap >/dev/null 2>&1 \
    || { echo "sealed: bwrap (bubblewrap) is missing, so nothing can be kept from the user's MComix data; refusing to run" >&2; exit 2; }

# The real home, whatever HOME says: a run that sets HOME to a decoy still
# must not reach the real folders.
home=$(getent passwd "$(id -u)" 2>/dev/null | cut -d: -f6)
[ -n "$home" ] || home=$HOME

decoy() {   # the loop's own folders: a decoy XDG_*_HOME lies there
    case "$1" in "$SKILL_DIR"/*|"$EXPORT_DIR"/*) return 0 ;; esac
    return 1
}

args=(--dev-bind / /)
seen=" "
hide() {   # hide <dir> [if-present]
    local d=${1%/}
    case "$seen" in *" $d "*) return 0 ;; esac
    seen+="$d "
    if [ -d "$d" ]; then args+=(--tmpfs "$d")
    elif [ -z "${2:-}" ] && [ -d "${d%/*}" ]; then args+=(--tmpfs "$d")
    fi
}
for base in "$home/.config" "${XDG_CONFIG_HOME:-}" "$home/.local/share" "${XDG_DATA_HOME:-}" "$home/.cache" "${XDG_CACHE_HOME:-}"; do
    [ -n "$base" ] || continue
    decoy "$base/" && continue
    hide "$base/mcomix"
done
for base in "$home/.cache" "${XDG_CACHE_HOME:-}"; do
    [ -n "$base" ] && ! decoy "$base/" && hide "$base/thumbnails" if-present
done
for id in io.github.twwn.mcomix net.sourceforge.mcomix; do
    hide "$home/.var/app/$id" if-present
done
# Read as an empty list; GTK's write, a rename onto it, fails and warns.
# Each bind reads a descriptor of its own.
fd=9
for f in "$home/.local/share/recently-used.xbel" "${XDG_DATA_HOME:+$XDG_DATA_HOME/recently-used.xbel}"; do
    [ -n "$f" ] && [ -f "$f" ] || continue
    decoy "$f" && continue
    case "$seen" in *" $f "*) continue ;; esac
    seen+="$f "
    eval "exec $fd</dev/null"
    args+=(--ro-bind-data "$fd" "$f")
    fd=$((fd - 1))
done

# No run reaches the GPU either. Each Xvfb opened the NVIDIA render node
# (/dev/dri/renderD128, libnvidia-allocator), and a GTK window without
# GSK_RENDERER=cairo took Vulkan on the card; a GPU firmware fault (Xid 62,
# "PMU halted") during a mutant run on 2026-12-05 took the display down
# until a hard reset. Hidden, Xvfb, Mesa and GTK render in software.
[ -d /dev/dri ] && args+=(--tmpfs /dev/dri)
for n in /dev/nvidia*; do
    [ -c "$n" ] && args+=(--ro-bind /dev/null "$n")
done
[ -d /dev/nvidia-caps ] && args+=(--tmpfs /dev/nvidia-caps)

exec bwrap "${args[@]}" --die-with-parent -- "$@"
