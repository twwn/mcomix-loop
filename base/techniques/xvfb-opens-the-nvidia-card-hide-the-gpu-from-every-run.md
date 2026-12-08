---
type: Technique
title: "Xvfb opens the NVIDIA card: hide the GPU from every run"
tags: [gtk]
sources:
  - { resource: "repo:test/__init__.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-06T01:30:00Z" }
---

- **Every Xvfb here opens the NVIDIA render node.** Under xvfb-run, `ls -l /proc/$(pgrep -n Xvfb)/fd` shows `/dev/dri/renderD128`, and its maps hold `libnvidia-allocator.so` (xorg-server-xvfb 21.1.26, driver 620.85.02). A GTK window with no `GSK_RENDERER` also takes Vulkan on the card and opens `/dev/nvidia0`, `/dev/nvidiactl` and `/dev/nvidia-modeset`. The suite's own processes do not, because `test/__init__.py` sets `GSK_RENDERER=cairo`: the probe below printed no device descriptors with cairo.
- **Why it matters:** on 2026-12-05 at 23:47, during a hand-mutant run (one `pytest -n 8` under a new Xvfb every 15 s), the GPU firmware faulted (`Xid 62`, "PMU halted", then `Xid 154`, recovery "PF FLR"). The display stayed dead until a hard reset. The host did not run out of memory: `journalctl -b -1` has no OOM kill, and the machine ran on for 23 minutes. Whether the Xvfb clients caused the fault is not proven. They are the loop's only use of the card, so they are taken off it.
- **The fix:** run with `/dev/dri` emptied and every `/dev/nvidia*` node bound to `/dev/null`. `sealed.sh` does this for every run since 2026-12-06 (corrected at 63c8f20e: `STATE/probes/nogpu.sh`, the stopgap before, is no longer needed), so the gates and every sealed probe are covered with no wrapper. Hidden, Xvfb holds no GPU descriptor, GTK falls back to `GLRenderer` (llvmpipe) when no renderer is named, and the whole suite still passed: 5812 passed, 3 skipped, 12 xfailed in 27.89 s at 1c298198. Without `GSK_RENDERER=cairo`, Gdk warns "Vulkan: ... Failed to detect any valid GPUs". The suite names cairo, so it never sees that warning.
- **The probe:** a script that imports Gtk, presents a window, turns the main context 200 times and lists `/proc/self/fd` entries under `/dev/nvidia` or `/dev/dri`, plus `get_native().get_renderer()`. Run it with and without `GSK_RENDERER` and with and without the mask.
- **Read the kernel's view of a crash before believing "out of memory":** `journalctl -b -1 -o short-iso | grep -iE 'oom|killed process'`, then `grep NVRM | awk '{print substr($1,1,16)}' | uniq -c` for GPU faults per minute. The Claude Code transcripts in `~/.claude/projects/-tmp-mcomix-git/` (subagents under `<session>/subagents/`) survive a reset of `/tmp`, and show what was running.
