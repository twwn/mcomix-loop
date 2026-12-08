#!/usr/bin/env bash
# nogpu.sh <command> [args...]: runs the command with the GPU hidden
# (/dev/dri emptied, every /dev/nvidia* node replaced by /dev/null), so
# neither Xvfb nor GTK nor Mesa opens the card. Wrap gates.sh, sealed.sh and
# any xvfb-run in it until sealed.sh hides the GPU itself (the patch in
# state/scratch/prompt-correction-sealed-gpu.patch).
set -u
args=(--dev-bind / /)
[ -d /dev/dri ] && args+=(--tmpfs /dev/dri)
for n in /dev/nvidia*; do
    [ -c "$n" ] && args+=(--ro-bind /dev/null "$n")
done
[ -d /dev/nvidia-caps ] && args+=(--tmpfs /dev/nvidia-caps)
exec bwrap "${args[@]}" --die-with-parent -- "$@"
