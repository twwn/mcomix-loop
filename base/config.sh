# Copy to state/config.sh. Sourced by every script in scripts/; plain bash.
# The loop reads these and never edits this file.

WORKERS=8        # pytest-xdist workers. Measure: -n auto is slower on a suite this
                 # short because worker start-up dominates. 8 was the optimum on
                 # the author's machine.
T_PYTEST=60      # seconds, the suite and any probe; a hang is reported as HUNG
T_FLAKE8=60
T_MYPY=120
# gates.sh runs the test files a change touches twice more: under the floors venv
# (FLOORS_PYTHON, default state/scratch/floorsenv/bin/python), and SLOW_RUNS (3)
# times on two processors under SLOW_WORKERS (4) workers, at most GATE_CHUNK (8)
# files a run, each run inside T_PYTEST.
# GATE_CHUNK=8
# A gate that passed on the same tree within GATE_CACHE_MINUTES prints that pass
# instead of running again (gates.sh --fresh runs it); 0 never keeps one. A run
# waits up to GATE_LOCK_WAIT seconds for another gates.sh's suite on this machine,
# then runs beside it; a wait and a run should fit in BASH_DEFAULT_TIMEOUT_MS.
# GATE_CACHE_MINUTES=180
# GATE_LOCK_WAIT=180

# Where `gates.sh --export` unpacks a clean tree (default: state/scratch/).
# On Python 3.12, and 3.13 before 3.13.6, the forkserver listens on a socket file
# whose path Linux caps at 108 bytes, and the suite puts its temporary files
# inside the tree, so an export under a long path fails every test that opens a
# PDF ("AF_UNIX path too long"). From 3.13.6 on, 3.14 and 3.15 included, Python
# falls back to the system's temporary directory when the path would be too long.
# Its database tests commit to files inside the tree too, an fsync each: where an
# fsync is slow (5.2 ms on the author's XFS, none on a tmpfs), the suite took 73 s
# from an export there against 30 s in a checkout on a tmpfs, past T_PYTEST.
# EXPORT_DIR=/tmp/mcomix-loop

# Checkouts that other sessions own, as absolute paths. The guard refuses any
# command, Edit or Write that names one. Empty means none.
FOREIGN=()
# FOREIGN=(/home/me/src/mcomix-pr-prep)

# Sweeps, when no lead can be worked (sweep.md). A lens that found nothing runs
# again after SWEEP_EVERY commits under mcomix/ or docs/; 0 means no sweeps.
# After SWEEP_RETIRE empty runs in a row a lens is retired: it rests SWEEP_EVERY
# commits for each of them, and runs sooner only when you name it. 0: never.
# SWEEP_WIDTH is the number of auditors at once, each a whole subagent's tokens.
# SWEEP_MODEL (haiku, sonnet, opus, fable) and SWEEP_EFFORT (low, medium, high,
# xhigh, max) are what an auditor runs at. The main thread checks every lead
# itself, so a cheaper auditor's false leads come back as its own cost, and a lens
# that misses what is there rests. It may name another tier for a lens of one
# sweep, up to opus/high, and fable only where you name it for that run: a lens
# on Fable took about three times the window a Sonnet one did (sweep.md).
# SWEEP_FEATURES=1 lets a sweep also look for what MComix lacks, reading other
# programs' manuals and trackers on the web. What it proposes is built only if a
# ruling gives new features to the loop; otherwise it waits as a question.
SWEEP_EVERY=25
SWEEP_RETIRE=3
SWEEP_WIDTH=5
SWEEP_MODEL=sonnet
SWEEP_EFFORT=high
SWEEP_FEATURES=0
# SWEEP_CALLS is the number of tool calls an auditor stops at. Each call reads
# again all that came before it, so an auditor's cost grows faster than its
# calls: at sonnet/high, 49 to 86 requests cost the author's auditors 1.7 to 3.0
# USD each at list prices, two thirds to three quarters of it cache reads.
SWEEP_CALLS=40

# The plan's 5-hour window, as the status line in settings-snippet.json reads
# it. WINDOW_RESERVE is the percent kept for finishing an iteration: past 100
# minus it, the loop starts nothing new and waits for the reset. A sweep starts
# only the lenses that fit below it; SWEEP_LENS_COST is the percent one lens
# takes until sweeps.log has measured it (5 to 7 on the author's plan).
# WEEK_RESERVE is the percent of the 7-day window left to your own sessions:
# past 100 minus it, the loop starts nothing new until the week resets.
WINDOW_RESERVE=10
WEEK_RESERVE=15
SWEEP_LENS_COST=7

# The only GitHub writes the guard lets through. ISSUES_REPO (owner/name):
# gh issue create, edit, comment, close and reopen, each with --repo naming
# it; state.sh reads its issues and discussions. ISSUES_PROJECT
# (owner/number, from the project's URL): gh project item-add, item-edit and
# field-create on it, as `<number> --owner <owner>`; the token needs the
# project scope (gh auth refresh -s project). Empty: none.
ISSUES_REPO=""
ISSUES_PROJECT=""
# ISSUES_REPO=me/mcomix
# ISSUES_PROJECT=me/1
