---
type: Iteration Notes
---
## Gate numbers as of 97e1ba85 (seed from another installation; re-baseline)

    97e1ba85        suite 5902 passed, 3 skipped, 12 xfailed; flake8 silent; mypy OK in 189 files
    space-saving    STATE/scratch/shrinkbench (mk.py makes the books, bench.py MODE SRC WORK; AT_ONCE, PRE, KIND, ROOT env): survey of 8 books x24 JPEG 3000x5200 1.88 s at 08094473 (17.43 s before); shrink 8 books 16.46/12.17 s one/two at once (13.17 s at 6382944c, 16.9 of 24 logical CPUs busy); lossless 8 PNG books 59.71 s with 22.2 of 24 busy; repack of 8 stored PNG books 0.61 s at c1396210; repack 8 books x24 JPEG 1/2/4/8 at once (STATE/scratch/repackbench, bench.py with KIND=7z|rar|zipdefl): 7z 11.37/5.53/3.01/1.66 s, RAR 10.29/5.14/2.88/1.98 s
    duplicates      mostly-white find() 5.95 s at 9e12fbcf (8.04 before); find() at 00aa913f: smooth set (STATE/probes/dup_find_profile.py time) 0.89 s, drawn set (STATE/scratch/dup_drawn_time.py) 1.10 s (26.12: 0.66 and 0.69 s). Recall (STATE/scratch/dupprobe): cut covers 33/160 missed, mirror+cut 23, jpeg40 0, half 0, grey+jpeg 1; 3-page cut books 2/80, 6-page 0/80.
    floors venv     whole suite 4421 passed, 16 skipped, 20 xfailed at e62965cc (Pillow 10.1.0, PyGObject 3.46.0; STATE/scratch/floorsenv, CPython 3.12.14)
    catalogues      24, 955 translated each at 97e1ba85; no "..." in any msgid or compiled message
    deprecations    15 names reached (at 840d5c6d)
    coverage        96% of 22357 statements, 814 missed (at e9303ee2)
    import time     mcomix.main 137.0 ms best of five (at 107f30d7)
    code scanning   no open alerts (2026-12-06, at 6382944c); Scorecard's analysis of 2026-12-03 (822c61b4) has no error
    CONFIG_FORMAT_VERSION 13 (since c23c32f2); DB_VERSION 15 (since 9bed2f80)
Quiet iterations: 0

## Campaign

None open.

## Questions for the user

None.

## What the last iteration changed

Nothing on this installation yet. These notes were seeded from another installation; the gate numbers above are that checkout's, and the leads below were true there. Re-baseline the gates on a clean tree, then rewrite this file as your own.

## Leads worth picking up

- After the campaign: a comment at LIBRARY_COVERS_PATH in mcomix/constants.py saying why the stored covers stay in the data folder (ruling 2026-12-09).
- Lead P1 (low, feature, Small): the manual zoom level is lost on restart while 'zoom mode' is kept; zoom.py:84 starts _user_zoom_log at IDENTITY_ZOOM_LOG; `git grep -n user_zoom -- mcomix/preferences.py` empty. Keep it window-wide as one int preference, reset where a fit-mode change resets it (main.py:1957). One peer ticket (YACReader #585): thin.
- Lead 46 (low): Repack drops RAR/7z/tar empty folders and RAR comments (ruling 2026-12-06 keeps ZIP only). Only if the user asks.
- Lead 42b (low): coarse hash misses 33/160 cut covers (STATE/scratch/dupprobe/test_zz_duprecall.py). Only an idea costing < 1/10 of find().
- Lead 41: fruitless looks since 98368348: 0.
- After every loop commit: `git bundle create /home/<user>/.claude/skills/mcomix-loop/state/scratch/unpushed.bundle origin/main..main`.
- Commits fcc0c8e1 to f27d9264 hold tests that write the user's real bookmarks: never run those commits' tests except through sealed.sh.
- GTK prompts for upstream: STATE/scratch/gtk-prompts/README.md (keep).
- Lead 01p: after Monday's flatpak-updates run, `gh run list --repo twwn/mcomix --workflow flatpak-updates.yml --limit 2`. Lead 01n: first x86_64 Flatpak run on an AWS runner shows no "Invalid cross-device link" (0f597560). Lead 01o: worker segfault in test_file_chooser.py setUp under 3.15 (run 46554171568) if it recurs.
- Lead 01h waits on question 21; the folders view on 41.
- STATE/scratch/sf/changelog.md is current through 97e1ba85 (loop/onto-e519 hashes).

## Prompt corrections

None.
