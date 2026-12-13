#!/usr/bin/env bash
# Verification gates for the MComix loop.
#
#   gates.sh [pytest|static|all|deprecations] [--tree <dir>] [--export[=<rev>]] [--fresh]
#
#   all (default)   pytest as below, with flake8 and mypy beside its second part
#   pytest          the suite alone, then the touched test files again, at once:
#                   under the floors venv, and three times on two processors each
#   static          flake8 --select=F and mypy only, side by side
#   deprecations    DeprecationWarning names the last pytest log reached (no run)
#   --tree <dir>    run in <dir> instead of the checkout (a campaign worktree)
#   --export[=rev]  run on a clean `git archive` of <rev> (default HEAD) of the
#                   main repository, unpacked under the scratch directory
#   --fresh         run even the gates that already passed on this tree
#
# A gate that passed on the same tree within GATE_CACHE_MINUTES (180) does
# not run again: it prints the lines of that run, each marked "(same tree,
# passed at HH:MM)". See "Kept results" below.
#
# Exit 0 when every gate passed, 1 otherwise, 2 on a usage error.
# Full logs: <skill>/state/scratch/{pytest,flake8,mypy}.txt; for a --tree other
# than the checkout, <skill>/state/scratch/logs/<tree>/, so that gates running
# at once in two worktrees (subagents of a campaign) keep their logs apart; for
# a second loop session on the same checkout, <skill>/state/scratch/logs/session-<id>/
# (below). The last line names the directory.
#
# A tree under the scratch or export directory shares one mypy cache,
# <skill>/state/scratch/mypy-cache. An export is new every time, and mypy
# took 24 s on one without a cache, under a second with one. The cache checks
# every module against its source, so trees can share it.
#
# The timeouts are `timeout -k 5` inside the command on purpose: the Bash
# tool's own timeout moves an overrunning command to the background instead
# of killing it, so only this surfaces a hang (exit 124). Under xvfb-run the
# timeout goes inside it, round the Python run: xvfb-run has no trap, so one
# killed from outside leaves its /tmp/xvfb-run.XXXXXX behind (20 there on
# 2026-11-17), while one whose command returns 124 cleans up. A second,
# longer timeout outside it catches an xvfb-run that never starts its command.
#
# Every pytest run goes through sealed.sh, which hides the user's real MComix
# data, configuration and cache behind empty folders: a test that reached them
# once replaced the user's bookmarks, at commits the gates may still be run
# on (an export, a bisect). Without bwrap the suite does not run.
#
# Kept results. A gate that passes is kept in <skill>/state/scratch/gates-kept/
# under a key: the tree's content (tracked and untracked files, ignored ones
# left out, as `git add -A` would stage them, hashed through a scratch index so
# that the real index is not touched; for an export, the revision's tree), the
# tree's place, the touched test files, both interpreters (version, and when
# their site-packages last changed), the settings and this script and
# sealed.sh. A commit of a tree that was gated is the same tree, and so is the
# next iteration's check of it: they print the kept lines. The pytest and the
# static gates are kept apart, so `gates.sh` after `gates.sh pytest` runs only
# flake8 and mypy. A failure is never kept, and drops what was kept for the key.
# A tree other than a checkout's top level or an export is never kept.
# GATE_CACHE_MINUTES=0 turns this off.
#
# The suite and what runs after it hold a lock that every gates.sh on this
# machine takes, whichever checkout and session it serves: two suites at once
# share the processors, and both ran into T_PYTEST so on 2026-11-16. A run
# waits for the other up to GATE_LOCK_WAIT seconds (180, so that a wait and a
# run stay inside the Bash tool's 300 s), says so in a "lock:" line and in
# <skill>/state/scratch/lock-waits.log, and past it runs beside the other.

set -u

case "$0" in */*) . "${0%/*}/paths.sh" ;; *) . ./paths.sh ;; esac
REPO=$(resolve_repo) || { echo "gates: $PWD is not an MComix checkout (mcomix/, test/, mcomix/constants.py); start claude in one" >&2; exit 2; }

mode=all
tree=$REPO
export_rev=""
fresh=""

while [ $# -gt 0 ]; do
    case "$1" in
        pytest|static|all|deprecations) mode=$1 ;;
        --tree) shift; tree=${1:?--tree needs a directory} ;;
        --tree=*) tree=${1#--tree=} ;;
        --export) export_rev=HEAD ;;
        --export=*) export_rev=${1#--export=} ;;
        --fresh) fresh=1 ;;
        -h|--help) sed -n '2,/^# Exit 0/p' "$0"; exit 0 ;;
        *) echo "gates: unknown argument: $1" >&2; exit 2 ;;
    esac
    shift
done

mkdir -p "$SCRATCH"

case "$tree" in /*) ;; *) tree=$REPO/$tree ;; esac         # --tree may be relative to the checkout
logs=$SCRATCH
if [ -z "$export_rev" ]; then
    cd "$tree" || { echo "gates: cannot cd to $tree" >&2; exit 2; }
    tree=$PWD
    if [ "$tree" != "$REPO" ]; then
        name=${tree#"$REPO"/.claude/worktrees/}; name=${name#"$SCRATCH"/}; name=${name#/}
        logs=$SCRATCH/logs/${name//\//_}
        mkdir -p "$logs"
    fi
fi

# A second loop session on the same checkout is allowed (a ruling), and keeps
# its gate logs and its stamp for the Stop hook apart from the first's: while
# another session's stamp is younger than GATE_SESSION_MINUTES (120), this
# session's go to SCRATCH/logs/session-<id>/. Past that, the other session is
# taken to be gone, and this one writes where the checkout's logs are.
stamp=$SCRATCH/gates.stamp
sid=${CLAUDE_CODE_SESSION_ID:-}
if [ "$logs" = "$SCRATCH" ] && [ -n "$sid" ] && [ -e "$stamp" ]; then
    IFS=$'\t' read -r other _ < "$stamp"
    if [ -n "$other" ] && [ "$other" != "$sid" ] \
        && [ -n "$(find "$stamp" -mmin -"${GATE_SESSION_MINUTES:-120}" 2>/dev/null)" ]; then
        logs=$SCRATCH/logs/session-${sid//[!A-Za-z0-9_-]/_}
        mkdir -p "$logs"
        stamp=$logs/gates.stamp
    fi
fi

if [ "$mode" = deprecations ]; then
    if [ ! -s "$logs/pytest.txt" ]; then
        echo "gates: no pytest log in $logs; run the suite first" >&2
        exit 2
    fi
    echo "deprecations reached by the last suite run ($(stat -c %y "$logs/pytest.txt" | cut -d. -f1)):"
    # A name is what follows DeprecationWarning or a subclass (PyGObject's
    # PyGIDeprecationWarning names its own API). PytestDeprecationWarning
    # is about pytest's configuration and names nothing: its "The" once
    # passed for a sixteenth name.
    grep -oE '[[:alnum:]_]*DeprecationWarning: [^[:space:]]+' "$logs/pytest.txt" \
        | grep -v '^PytestDeprecationWarning:' | sort -u
    exit 0
fi

own_checkout=""
if [ -n "$export_rev" ]; then
    sha=$(git -C "$REPO" rev-parse --short "$export_rev") || exit 2
    tree=$EXPORT_DIR/export-$sha
elif prefix=$(git rev-parse --show-prefix 2>/dev/null) && [ -z "$prefix" ]; then
    own_checkout=1
fi

# The test files this change touches - changed in the tree against HEAD, or,
# in a clean tree, those HEAD changed; in an export, those the exported
# revision changed - run twice more, where the CI differs from this machine
# (see the pytest gate below).
if [ -n "$export_rev" ]; then
    touched=$(git -C "$REPO" diff --name-only "$export_rev~1" "$export_rev" -- 'test/test_*.py' 2>/dev/null)
elif [ -n "$own_checkout" ]; then
    touched=$( { git diff --name-only HEAD -- 'test/test_*.py'
                 git ls-files --others --exclude-standard -- 'test/test_*.py'; } 2>/dev/null | sort -u)
    [ -n "$touched" ] || touched=$(git diff --name-only HEAD~1 HEAD -- 'test/test_*.py' 2>/dev/null)
else
    touched=""
fi
floors_python=${FLOORS_PYTHON:-$SCRATCH/floorsenv/bin/python}

# Kept results (see the head of this file).
KEPT=$SCRATCH/gates-kept
keep_minutes=${GATE_CACHE_MINUTES:-180}
key=""
scratch_tree() {   # the tree `git add -A` would commit, without touching the real index
    local index tmp hash rc
    index=$(git rev-parse --path-format=absolute --git-path index) || return 1
    tmp=$(mktemp "$SCRATCH/gates-index.XXXXXX") || return 1
    if [ -e "$index" ]; then cp "$index" "$tmp"; else rm -f "$tmp"; fi
    GIT_INDEX_FILE=$tmp git add -A >/dev/null 2>&1 && hash=$(GIT_INDEX_FILE=$tmp git write-tree)
    rc=$?
    rm -f "$tmp"
    [ "$rc" -eq 0 ] && echo "$hash"
}
interpreter() {    # <python>: its version, and when each of its site-packages last changed
    [ -x "$1" ] || command -v "$1" >/dev/null 2>&1 || { echo none; return; }
    (cd / && "$1" -c 'import os, sys
print(" ".join(sys.version.split()), *(int(os.stat(p).st_mtime) for p in sys.path
      if p.endswith(("site-packages", "dist-packages")) and os.path.isdir(p)))') 2>/dev/null || echo none
}
if [[ "$keep_minutes" =~ ^[1-9][0-9]*$ ]]; then
    content=""
    if [ -n "$export_rev" ]; then content=$(git -C "$REPO" rev-parse "$export_rev^{tree}" 2>/dev/null)
    elif [ -n "$own_checkout" ]; then content=$(scratch_tree)
    fi
    if [ -n "$content" ]; then
        key=$( { printf '%s\n' "$tree" "$content" "$touched" \
                   "$WORKERS $T_PYTEST $T_FLAKE8 $T_MYPY ${GATE_CHUNK:-8} ${SLOW_WORKERS:-4} ${SLOW_RUNS:-3} $floors_python"
                 interpreter python3; interpreter "$floors_python"
                 cat "$SKILL_DIR/scripts/gates.sh" "$SKILL_DIR/scripts/sealed.sh"; } | sha1sum )
        key=${key%% *}
        mkdir -p "$KEPT"
        find "$KEPT" -type f -mmin +"$keep_minutes" -delete 2>/dev/null
    fi
fi
kept() {      # <gate>: the lines a pass of this gate on this key printed, marked
    local f=$KEPT/$key.$1 at now line
    [ -n "$key" ] && [ -z "$fresh" ] && [ -s "$f" ] || return 1
    { IFS= read -r at; [[ "$at" =~ ^[0-9]+$ ]] || return 1
      printf -v now '%(%s)T' -1
      [ $((now - at)) -le $((keep_minutes * 60)) ] || return 1
      printf -v at '%(%H:%M)T' "$at"
      while IFS= read -r line; do echo "$line (same tree, passed at $at)"; done; } < "$f"
}
keep() {      # <gate> <lines> <status>: keep a pass, drop what was kept on a failure
    [ -n "$key" ] || return 0
    if [ "$3" -eq 0 ]; then
        { printf '%(%s)T\n' -1; printf '%s\n' "$2"; } > "$KEPT/$key.$1"
    else
        rm -f "$KEPT/$key.$1"
    fi
}

kept_pytest="" kept_static="" run_pytest="" run_static=""
case "$mode" in all|pytest) kept_pytest=$(kept pytest); [ -n "$kept_pytest" ] || run_pytest=1 ;; esac
case "$mode" in all|static) kept_static=$(kept static); [ -n "$kept_static" ] || run_static=1 ;; esac

if [ -n "$export_rev" ] && { [ -n "$run_pytest" ] || [ -n "$run_static" ]; }; then
    rm -rf "$EXPORT_DIR"/export-*                    # one export at a time
    mkdir -p "$tree"
    git -C "$REPO" archive "$export_rev" | tar -x -C "$tree" || exit 2
    echo "export: $export_rev ($sha) unpacked at $tree"
    cd "$tree" || { echo "gates: cannot cd to $tree" >&2; exit 2; }
fi

mypy_cache=()
case "$tree" in "$SCRATCH"/*|"$EXPORT_DIR"/*) mypy_cache=(--cache-dir "$SCRATCH/mypy-cache") ;; esac

# Stamp for the Stop hook: the gates ran now, in this session, for this
# checkout; LOOP_NOTES must be newer by the end of the iteration. Reset the
# hook's block counter for this run.
printf '%s\t%s\n' "$sid" "$REPO" > "$stamp"
rm -f "${stamp%/*}/stop-blocks"

status=0

run_static() {   # [processors]: flake8 beside mypy; prints their lines, fails if either did
    local pin=() rc mypy_rc flake8_pid st=0
    [ -n "${1:-}" ] && pin=(taskset -c "$1")
    ${pin[@]+"${pin[@]}"} timeout -k 5 "$T_FLAKE8" python3 -m flake8 --select=F mcomix/ test/ \
        > "$logs/flake8.txt" 2>&1 9<&- &
    flake8_pid=$!
    ${pin[@]+"${pin[@]}"} timeout -k 5 "$T_MYPY" python3 -m mypy ${mypy_cache[@]+"${mypy_cache[@]}"} mcomix \
        > "$logs/mypy.txt" 2>&1 9<&-
    mypy_rc=$?
    wait "$flake8_pid"
    rc=$?
    if [ "$rc" -eq 124 ]; then
        echo "flake8: HUNG, killed after ${T_FLAKE8}s"; st=1
    elif [ "$rc" -ne 0 ] || [ -s "$logs/flake8.txt" ]; then
        echo "flake8: $(wc -l < "$logs/flake8.txt") lines (exit $rc); first: $(head -1 "$logs/flake8.txt")"
        st=1
    else
        echo "flake8: silent"
    fi

    rc=$mypy_rc
    if [ "$rc" -eq 124 ]; then
        echo "mypy: HUNG, killed after ${T_MYPY}s"; st=1
    elif [ "$rc" -ne 0 ]; then
        echo "mypy: FAILED (exit $rc): $(tail -1 "$logs/mypy.txt")"
        st=1
    else
        echo "mypy: $(tail -1 "$logs/mypy.txt")"
    fi
    return "$st"
}

LOCK=/tmp/mcomix-loop-gates.lock
lock() {      # take the machine's gates lock on fd 9; see the head of this file
    local who waited t0=$SECONDS
    command -v flock >/dev/null 2>&1 || return 0
    : >> "$LOCK" 2>/dev/null
    exec 9< "$LOCK" || return 0
    if ! flock -n 9; then
        who=$(cat "$LOCK.who" 2>/dev/null)
        if flock -w "${GATE_LOCK_WAIT:-180}" 9; then
            waited="waited $((SECONDS - t0)) s for the gates of ${who:-another run}"
        else
            waited="waited $((SECONDS - t0)) s for the gates of ${who:-another run}, then ran beside them"
        fi
        echo "lock: $waited"
        printf '%(%F %T)T\t%s\t%s\n' -1 "$tree" "$waited" >> "$SCRATCH/lock-waits.log"
        case "$waited" in *beside*) return 0 ;; esac
    fi
    printf 'pid %s in %s, since %(%T)T\n' "$$" "$tree" -1 > "$LOCK.who" 2>/dev/null
}

[ -n "$kept_pytest" ] && printf '%s\n' "$kept_pytest"
static_lines="" static_rc=0 static_done=""
if [ -n "$run_pytest" ]; then
    # The display: -a takes the first number without a lock file, so two runs
    # started together both take :99. One Xvfb dies, both suites share the
    # other, the first to finish takes it from under the second, and the run
    # whose Xvfb died ends in 1 whatever pytest returned (its `kill` fails under
    # set -e). -d lets Xvfb pick a free one itself; not every xvfb-run has it,
    # and without it the runs that start together below start a second apart.
    display=-a
    xvfb-run --help 2>&1 | grep -q -- --auto-display && display=-d
    # The CI's screen: xvfb-run's own default is 640x480 here, and a window
    # is as large as the screen lets it be. The timeout goes inside xvfb-run,
    # round the Python run, so that xvfb-run cleans up after a hang; the outer
    # one is the backstop (see the head of this file). Nothing under it keeps
    # the lock's descriptor: a process left behind would hold the lock.
    command -v bwrap >/dev/null 2>&1 \
        || { echo "pytest: NOT RUN: bwrap (bubblewrap) is missing, and the suite runs only sealed off from the user's MComix data (scripts/sealed.sh)"; exit 1; }
    under_xvfb() {
        env -u WAYLAND_DISPLAY GDK_BACKEND=x11 timeout -k 5 $((T_PYTEST + 30)) "$SKILL_DIR/scripts/sealed.sh" \
            xvfb-run "$display" -s "-screen 0 1280x1024x24" timeout -k 5 "$T_PYTEST" "$@" 9<&-
    }
    lock
    under_xvfb python3 -m pytest test/ -q -n "$WORKERS" > "$logs/pytest.txt" 2>&1
    rc=$?
    pytest_rc=0
    # Grep, never tail: the summary line is interleaved with warning output.
    summary=$(grep -E '[0-9]+ (passed|failed|error)' "$logs/pytest.txt" | tail -1)
    if [ "$rc" -eq 124 ] || [ "$rc" -eq 137 ]; then
        lines="pytest: HUNG, killed after ${T_PYTEST}s (a hang is a finding); last line: $(tail -1 "$logs/pytest.txt")"
        pytest_rc=1
    elif [ "$rc" -ne 0 ] || [ -z "$summary" ]; then
        lines="pytest: FAILED (exit $rc): ${summary:-no summary line; see $logs/pytest.txt}"
        pytest_rc=1
    else
        lines="pytest: $summary"
    fi
    echo "$lines"

    # The touched test files run twice more, where the CI differs from this
    # machine. Most tests that passed here and failed in the CI failed under
    # the oldest libraries MComix supports (the floors job: PyGObject 3.46,
    # the floor then, could not hand a render node to Python), or on a runner
    # with four processors, where a worker thread had not answered yet.
    #
    # At most GATE_CHUNK files go into one run, each run inside T_PYTEST: 33
    # window-test files were 76% through a single slow run when T_PYTEST killed
    # it, and nothing had hung. The floors chunks run one after another, under
    # SLOW_WORKERS workers, as the CI's floors job runs on its four processors.
    # Every chunk runs SLOW_RUNS times on python3, each run on two processors
    # of its own under SLOW_WORKERS workers, all at once as far as the machine
    # has pairs to spare. Meanwhile the floors chunks, and in `all` flake8 and
    # mypy, run on the processors above those pairs, which leaves each slow run
    # its two processors as before (on the author's machine a pair is one
    # core's two threads). The suite runs alone, before all of them: beside
    # them it would run slower, and nearer its timeout. FLOORS_PYTHON is the
    # floors venv's interpreter. One chunk logs to floors.txt and slow.<run>.txt;
    # more log to floors-<n>.txt and slow-<n>.<run>.txt.
    files=()
    for f in $touched; do [ -f "$f" ] && files+=("$f"); done
    rm -rf "$logs"/floors*.txt "$logs"/slow*.txt "$logs"/slow*.rc "$logs"/slow*.failed "$logs"/gates-side.*
    if [ ${#files[@]} -eq 0 ]; then
        line="floors, slow: no test file touched"
        echo "$line"
        lines+=$'\n'$line
    else
        per=${GATE_CHUNK:-8}
        workers=${SLOW_WORKERS:-4}
        runs=${SLOW_RUNS:-3}
        chunks=()                     # each a space-separated list of file names
        for ((i = 0; i < ${#files[@]}; i += per)); do chunks+=("${files[*]:i:per}"); done
        n=${#chunks[@]}
        chunk_log() { if [ "$n" -eq 1 ]; then echo "$logs/$1.txt"; else echo "$logs/$1-$2.txt"; fi; }
        slow_log() { if [ "$n" -eq 1 ]; then echo "$logs/slow.$2.txt"; else echo "$logs/slow-$1.$2.txt"; fi; }
        count() { local m; m=$(grep -oE "[0-9]+ $1" <<< "$2" | head -1); m=${m%% *}; echo "${m:-0}"; }
        what="${#files[@]} files"; [ "$n" -gt 1 ] && what+=" in $n chunks"
        # Runs at once in one tree would race on .pytest_cache; none reads it.
        nocache=(-p no:cacheprovider)

        run_floors() {   # [processors]: the floors chunks one after another; prints the floors line
            local pin=() bad="" passed=0 skipped=0 last="" c log rc
            if [ ! -x "$floors_python" ]; then
                echo "floors: SKIPPED, no interpreter at $floors_python (STATE/scratch/floorsenv: technique \"A test that passes here and fails in the CI\")"
                return 0
            fi
            [ -n "${1:-}" ] && pin=(taskset -c "$1")
            for ((c = 0; c < n; c++)); do
                log=$(chunk_log floors $((c + 1)))
                # shellcheck disable=SC2086  # a chunk is a list of file names
                under_xvfb ${pin[@]+"${pin[@]}"} "$floors_python" -m pytest ${chunks[c]} -q -rs -n "$workers" "${nocache[@]}" > "$log" 2>&1
                rc=$?
                last=$(grep -E '[0-9]+ (passed|failed|error|skipped)' "$log" | tail -1)
                if [ "$rc" -eq 124 ] || [ "$rc" -eq 137 ]; then
                    bad+="${bad:+; }HUNG, killed after ${T_PYTEST}s: $log"
                elif [ "$rc" -ne 0 ] || [ -z "$last" ]; then
                    bad+="${bad:+; }exit $rc: ${last:-no summary line}: $log"
                else
                    passed=$((passed + $(count passed "$last")))
                    skipped=$((skipped + $(count skipped "$last")))
                fi
            done
            if [ -n "$bad" ]; then
                echo "floors: FAILED ($what): $bad"; return 1
            elif [ "$n" -eq 1 ]; then
                echo "floors: $last (${files[*]})"
            else
                echo "floors: $passed passed, $skipped skipped ($what: ${files[*]})"
            fi
        }
        slow_run() {     # <log> <processors> <files>
            # shellcheck disable=SC2086  # a list of file names
            under_xvfb taskset -c "$2" python3 -m pytest $3 -q -n "$workers" "${nocache[@]}" > "$1" 2>&1
            echo $? > "$1.rc"
        }

        # The pairs: as many slow runs at once as leave six processors for the
        # floors run's four workers, flake8 and mypy; the rest wait for a pair.
        # With fewer than two processors above the pairs, the floors chunks and
        # flake8 and mypy run after the slow runs instead.
        procs=$(nproc)
        jobs=$((n * runs))
        at_once=$(( (procs - 6) / 2 )); [ "$at_once" -ge 1 ] || at_once=1
        [ "$at_once" -le "$jobs" ] || at_once=$jobs
        rest=""
        [ $((procs - 2 * at_once)) -ge 2 ] && rest=$((2 * at_once))-$((procs - 1))

        side=$(mktemp -d "$logs/gates-side.XXXXXX")
        floors_pid="" static_pid=""
        if [ -n "$rest" ]; then
            run_floors "$rest" > "$side/floors" & floors_pid=$!
            if [ -n "$run_static" ]; then
                run_static "$rest" > "$side/static" & static_pid=$!
            fi
        fi
        pids=()
        for ((j = 0; j < jobs; j++)); do
            [ "$j" -ge "$at_once" ] && wait "${pids[j - at_once]}"
            slot=$((j % at_once))
            cpus=$((2 * slot))-$((2 * slot + 1)); [ "$procs" -ge 2 ] || cpus=0
            [ "$display" = -a ] && [ "$j" -gt 0 ] && sleep 1
            slow_run "$(slow_log $((j / runs + 1)) $((j % runs + 1)))" "$cpus" "${chunks[j / runs]}" &
            pids+=($!)
        done
        for ((j = jobs - at_once; j < jobs; j++)); do wait "${pids[j]}"; done
        if [ -n "$floors_pid" ]; then
            wait "$floors_pid"; floors_rc=$?
            line=$(cat "$side/floors")
        else
            line=$(run_floors); floors_rc=$?
        fi
        [ "$floors_rc" -eq 0 ] || pytest_rc=1
        echo "$line"
        lines+=$'\n'$line

        bad="" passed=0 times=""
        for ((c = 0; c < n; c++)); do
            for ((r = 1; r <= runs; r++)); do
                log=$(slow_log $((c + 1)) "$r")
                rc=$(cat "$log.rc" 2>/dev/null) || rc="no exit status"
                last=$(grep -E '[0-9]+ (passed|failed|error)' "$log" | tail -1)
                case "$rc" in
                    0) [ "$r" -eq 1 ] && passed=$((passed + $(count passed "$last")))
                       times+="${times:+ / }${last##* in }" ;;
                    124|137) bad+="${bad:+; }HUNG in run $r of $runs, killed after ${T_PYTEST}s: $log" ;;
                    *) bad+="${bad:+; }run $r of $runs, exit $rc: ${last:-no summary line}: $log" ;;
                esac
            done
        done
        rm -f "$logs"/slow*.rc
        if [ -n "$bad" ]; then
            line="slow: FAILED ($what): $bad"; pytest_rc=1
        elif [ "$n" -eq 1 ]; then
            line="slow: $runs runs, each on two processors of its own: ${last% in *}, in $times"
        else
            line="slow: $runs runs of each chunk, each on two processors of its own, $passed passed in each round ($what)"
        fi
        echo "$line"
        lines+=$'\n'$line

        if [ -n "$static_pid" ]; then
            wait "$static_pid"; static_rc=$?
            static_lines=$(cat "$side/static")
            static_done=1
        fi
        rm -rf "$side"
    fi
    exec 9<&-                                  # the lock
    [ "$pytest_rc" -eq 0 ] || status=1
    keep pytest "$lines" "$pytest_rc"
fi

if [ -n "$run_static" ]; then
    [ -n "$static_done" ] || { static_lines=$(run_static); static_rc=$?; }
    echo "$static_lines"
    [ "$static_rc" -eq 0 ] || status=1
    keep static "$static_lines" "$static_rc"
elif [ -n "$kept_static" ]; then
    printf '%s\n' "$kept_static"
fi

# An export lies inside the skill's own repository when the skill is a git
# clone: name the revision exported, never the HEAD git finds above it.
if [ -n "$export_rev" ]; then
    at="$export_rev ($sha), exported"
    [ -n "$run_pytest$run_static" ] || at+=" earlier (not unpacked now)"
elif [ -n "$own_checkout" ]; then
    at=$(git rev-parse --short HEAD)
else
    at="no checkout of its own"
fi
reused=""
[ -n "$kept_pytest$kept_static" ] && reused=" (those of the last gates that ran; the lines marked \"same tree\" did not run now)"
echo "tree: $tree at $at; logs: $logs$reused"
exit $status
