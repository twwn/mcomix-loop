#!/usr/bin/env bash
# PreToolUse guard for the MComix loop (registered by SKILL.md for the session
# that invoked /mcomix-loop; matcher "Bash|Monitor|Write|Edit|Read|Grep|Glob").
#
# Exit 2 blocks the tool call and shows the stderr line to Claude. Exit 0
# leaves the call to the normal permission flow. Any other outcome (this
# script missing, a crash, the hook's timeout) blocks the call too, by
# `onFailure: block` in SKILL.md: a broken guard stops the loop instead of
# letting its calls through unchecked; so it exits only by `deny` or 0.
# The rules are the "never" rules of SKILL.md; the auto-mode classifier and
# the permission settings are the other two layers. This is a guard against the model's own mistakes, not
# a security boundary: it reads the command text, so `sh -c '...'` or a path
# spelled through a variable can get past it.
#
# A skill's hook does not fire inside a subagent. subagent-guard.sh, a hook in
# the user's settings, runs this script for the subagents of a session marked
# below, with the same input.
#
# Self-test:
#   printf '{"tool_name":"Bash","tool_input":{"command":"git stash"},"cwd":"<checkout>"}' | guard.sh; echo $?      # 2
#   printf '{"tool_name":"Bash","tool_input":{"command":"git log -3"},"cwd":"<checkout>"}' | guard.sh; echo $?   # 0

set -u
set -f   # tokens are compared as typed: `git add *` must reach the rule as `*`, not as the files it globs to
case "$0" in */*) . "${0%/*}/paths.sh" ;; *) . ./paths.sh ;; esac

# This runs before every Bash, Monitor, Write, Edit, Read, Grep and Glob call, so it starts as
# few processes as it can: one jq (or one python3) for the hook input, bash
# itself for every pattern, and python3 again only for a commit.

deny() { printf 'mcomix-loop guard: %s\n' "$1" >&2; exit 2; }
has() { [[ "$1" =~ $2 ]]; }   # has <text> <extended regex>

# The fields this guard reads, NUL-terminated: a command may hold newlines and tabs.
if command -v jq >/dev/null 2>&1; then
    fields() { jq -j '[.tool_name, .cwd, .tool_input.file_path // .tool_input.path, .tool_input.command, .tool_input.run_in_background, .session_id, .agent_id, .tool_input.pattern]
                      | map((. // "" | tostring) + "\u0000") | add' 2>/dev/null; }
else
    fields() { python3 -S -c 'import json, sys
d = json.load(sys.stdin)
t = d.get("tool_input") or {}
v = [d.get("tool_name"), d.get("cwd"), t.get("file_path") or t.get("path"), t.get("command"), t.get("run_in_background"), d.get("session_id"), d.get("agent_id"), t.get("pattern")]
sys.stdout.write("".join(("true" if x is True else "" if x in (None, False) else str(x)) + "\0" for x in v))' 2>/dev/null; }
fi
{ IFS= read -r -d '' tool; IFS= read -r -d '' cwd; IFS= read -r -d '' path
  IFS= read -r -d '' cmd; IFS= read -r -d '' bg; IFS= read -r -d '' session
  IFS= read -r -d '' agent; IFS= read -r -d '' pattern; } < <(fields)

REPO=$(resolve_repo "${cwd:-}") \
    || deny "this session's working directory is not an MComix checkout (mcomix/, test/, mcomix/constants.py); the loop only runs from inside one. Start claude there. To work on the skill itself, start a session without /mcomix-loop."
# Where a git command without -C runs: the checkout, or the worktree a subagent
# was started in. Not cwd as such: the main thread's can drift into state/.
case "${cwd:-}" in
    "$REPO"/.claude/worktrees/*) HERE=$cwd ;;
    *) HERE=$REPO ;;
esac

# Only the loop's session runs this hook in its main thread, so every call
# leaves that session's mark: subagent-guard.sh guards its subagents by it.
# Written again whenever the scratch directory has been cleared.
case "$session" in
    ""|*/*) ;;
    *) [ -e "$SESSIONS/$session" ] || { mkdir -p "$SESSIONS" && : > "$SESSIONS/$session"; } 2>/dev/null \
           || deny "cannot write $SESSIONS/$session, without which this session's subagents would run unguarded." ;;
esac

# An auditor's calls while a sweep is open, one empty file each, since the
# hooks of parallel calls run at once: past SWEEP_CALLS it may only write its
# report. Left to count for themselves, auditors briefed to stop at 40 made
# 41 to 92 (November 2026), and the late calls, which read the most, cost the
# most. WebSearch and WebFetch pass no hook here and are not counted.
if [ -n "$agent" ] && [ -e "$SWEEP/started" ] && [ "$SWEEP_CALLS" -gt 0 ] 2>/dev/null; then
    calls=$SWEEP/calls/${agent//[!A-Za-z0-9_-]/_}
    { [ -d "$calls" ] || mkdir -p "$calls"; } 2>/dev/null
    : 2>/dev/null > "$calls/${EPOCHREALTIME:-$SECONDS}.$$.$RANDOM"
    set +f; made=("$calls"/*); set -f
    if [ "${#made[@]}" -gt "$SWEEP_CALLS" ]; then
        report=""
        case "$tool:$path" in Write:"$SWEEP"/*.md) report=${path#"$SWEEP"/} ;; esac
        [[ -n "$report" && "$report" != */* && "$report" != *.brief.md ]] \
            || deny "this auditor has made ${#made[@]} tool calls, past the sweep's limit of $SWEEP_CALLS (SWEEP_CALLS): write your report now, with what you have shown, to $SWEEP/<your lens>.md; every other call is refused."
    fi
fi

# The user's real MComix data, configuration and cache, its Flatpak's folders
# and GTK's list of recent files: never read, listed, written or deleted, by
# any route. The tests and probes that run MComix code reach them from Python,
# where this guard cannot see; scripts/sealed.sh hides them from those runs.
SEALED=$SKILL_DIR/scripts/sealed.sh
real_dirs=("$HOME/.config/mcomix" "$HOME/.local/share/mcomix" "$HOME/.cache/mcomix"
           "$HOME/.var/app/io.github.twwn.mcomix" "$HOME/.var/app/net.sourceforge.mcomix")
for v in XDG_CONFIG_HOME XDG_DATA_HOME XDG_CACHE_HOME; do
    [ -n "${!v:-}" ] && real_dirs+=("${!v%/}/mcomix")
done
real_data() {   # real_data <path>: the path is in the user's real data
    local d p=$1
    case "$p" in '~/'*) p=$HOME/${p#'~/'} ;; esac
    case "$p" in */recently-used.xbel) return 0 ;; esac
    for d in "${real_dirs[@]}"; do
        case "$p" in "$d"|"$d"/*) return 0 ;; esac
    done
    return 1
}
real_data_help="the user's real MComix data, configuration and cache are never read, listed, written or deleted, by any route. A probe builds on test/__init__.py:MComixTest and runs under $SEALED; what it should have touched, look for in a decoy folder under $SCRATCH."

# ---------------------------------------------------------------- file tools
case "$tool" in
    Read|Grep|Glob)
        real_data "$path" && deny "$path: $real_data_help"
        [ "$tool" = Glob ] && real_data "$pattern" && deny "$pattern: $real_data_help"
        exit 0 ;;
    Write|Edit)
        if [ -n "$agent" ]; then
            case "$path" in
                "$SCRATCH"/*) ;;
                "$STATE"/*) deny "a subagent writes nothing in the bundle: it reports to the main thread, which keeps what it finds. Its own files go under $SCRATCH." ;;
                *) [ -e "$SWEEP/started" ] && deny "an auditor changes nothing: its probes and its report go under $SWEEP." ;;
            esac
        fi
        case "$path" in
            "$STATE"/index.md|"$TECHNIQUES"/index.md|"$DECISIONS"/index.md)
                deny "index.md is generated from the concepts' frontmatter (okf.py index, run by state.sh); edit the concept instead." ;;
            "$TECHNIQUES"/*.md|"$REJECTED")
                [ "$tool" = Write ] && [ -e "$path" ] \
                    && deny "${path##*/} exists: add to it or correct it in place with Edit; never overwrite a concept. A new technique is a new file." ;;
            "$DECISIONS"/*)
                deny "a ruling is recorded with okf.py ruling (a new file) and never edited: a changed ruling is a new one, with --replaces <the old one's file name>." ;;
            "$STATE"/config.sh|"$STATE"/project.md|"$COMMITS")
                deny "$path is the user's: settings and installation facts. Record what is wrong under 'Prompt corrections' in LOOP_NOTES." ;;
            "$STATE"/*) ;;
            "$SKILL_DIR"/*|*/.claude/commands/mcomix-loop.md)
                deny "the loop does not edit its own prompt or scripts; record the correction under 'Prompt corrections' in LOOP_NOTES." ;;
            "$HOME"/.claude/projects/*/memory/*)
                deny "Claude Code's auto memory is not this loop's memory: a ruling goes to $DECISIONS, a technique to $TECHNIQUES, a dead end to $REJECTED." ;;
        esac
        real_data "$path" && deny "$path: $real_data_help"
        for f in ${FOREIGN[@]+"${FOREIGN[@]}"}; do
            case "$path" in "$f"|"$f"/*) deny "$f belongs to another session." ;; esac
        done
        exit 0 ;;
    Bash|Monitor) ;;
    *) exit 0 ;;
esac

# ------------------------------------------------------------ shell commands
raw_cmd=$cmd
[ -z "$cmd" ] && exit 0
[ "$bg" = true ] && deny "no background commands in the loop: a hang must surface as a timeout, not vanish into a background task."
# What each auditor of an open sweep runs, so that the main thread can tell which
# one did what the user saw before it stops one (a stopped auditor's report is
# lost). The lens shows in the paths: its probes lie under $SWEEP/<lens>/.
if [ -n "$agent" ] && [ -e "$SWEEP/started" ]; then
    line=${raw_cmd//$'\n'/ }
    printf '%(%H:%M:%S)T\t%s\t%s\n' -1 "$agent" "${line:0:400}" >> "$SWEEP/commands.log" 2>/dev/null
fi

# Heredoc bodies are data (a commit message, a note being appended), not
# commands: drop every line between a `<<WORD` and its terminator before the
# text is inspected, keeping the line that carries the operator. A `<<<`
# here-string has no body: the lines after it are commands.
if [[ "$cmd" == *"<<"* ]]; then
    cmd=$(printf '%s\n' "$cmd" | awk '
        body == "" {
            s = $0; gsub(/<<</, "   ", s)
            if (match(s, /<<-?[[:space:]]*["'"'"']?[A-Za-z_][A-Za-z0-9_]*["'"'"']?/)) {
                d = substr(s, RSTART, RLENGTH); sub(/^<<-?[[:space:]]*/, "", d); gsub(/["'"'"']/, "", d)
                body = d
            }
            print; next
        }
        { line = $0; sub(/^\t+/, "", line); if (line == body) body = "" }
    ')
fi
# A continued line is one command; any other line is a command of its own, as
# after `;`: a probe written by heredoc and run on the next line is checked as
# that run, not as more arguments of `cat`.
flat=${cmd//$'\\\n'/ }
flat=${flat//$'\n'/ ; }
flat=${flat//$'\t'/ }
while [[ "$flat" == *"  "* ]]; do flat=${flat//  / }; done
# A quoted string with a space in it is text - a message, a pattern, a line
# being written - not a command: blank it, so "mypy" or "(a; b)" in a
# subject does not read as a command. One without a space is a word (a
# pattern, a path, `'*'`): it stays, but the separators in it separate
# nothing, so `'s/x/(mypy)/'` does not start a command either. What runs
# stays whole: the script of a `-c` (sh, bash, python) or an `eval`, and a
# double-quoted string with a command substitution in it. The checks for
# paths below see every string but a commit message's (`data`).
data=$flat
if [[ "$flat" == *[\"\']* ]]; then
    re_q="\"[^\"]*\"|'[^']*'"
    rest=${flat//\\\"/__}; rest=${rest//\\\'/__}    # an escaped quote neither opens nor closes
    flat=""; data=""
    while [[ "$rest" =~ $re_q ]]; do
        q=${BASH_REMATCH[0]}
        pre=${rest%%"$q"*}
        rest=${rest#*"$q"}
        text=$q; message=$q
        if [[ "$q" == \"* && ( "$q" == *'$('* || "$q" == *'`'* ) ]]; then
            :
        elif [[ "$q" == *[[:space:]]* ]]; then
            has "$pre" '(^|[[:space:]])(-[a-zA-Z]*c|eval)[[:space:]]+$' || text=${q:0:1}MSG${q:0:1}
            has "$pre" '(-m|--message)(=|[[:space:]]+)$' && message=${q:0:1}MSG${q:0:1}
        elif ! has "$pre" '(^|[[:space:]])(-[a-zA-Z]*c|eval)[[:space:]]+$'; then
            text=${q//[;|&()\`]/_}
        fi
        flat+=$pre$text; data+=$pre$message
    done
    flat+=$rest; data+=$rest
fi

for f in ${FOREIGN[@]+"${FOREIGN[@]}"}; do
    case "$data" in *"$f"*) deny "$f belongs to another session." ;; esac
done
case "$data" in
    *".config/mcomix"*|*".local/share/mcomix"*|*".cache/mcomix"*|*"recently-used.xbel"*|*".var/app/io.github.twwn.mcomix"*|*".var/app/net.sourceforge.mcomix"*)
        deny "real user data path in the command: $real_data_help" ;;
esac
for d in "${real_dirs[@]}"; do
    case "$data" in *"$d"*) deny "real user data path in the command: $real_data_help" ;; esac
done

# Rules below run per command segment, not over the whole string: a single
# command that appends to LOOP_TECHNIQUES and also runs `sed -i` on a source
# file, or that folds iteration.txt into LOOP_NOTES and then deletes
# iteration.txt, is two separate acts and only the wrong one is refused.

re_inplace='(^|[ ;&|(])(sed|perl)[[:space:]]+([^|;&]*[[:space:]])?(-[A-Za-z]*i|--in-place)|(^|[ ;&|(])truncate[[:space:]]'
re_tee='(^|[ ;&|(])tee[[:space:]]'
re_tee_append='tee[[:space:]]+(-[^ ]+[[:space:]]+)*(-a|--append)'
# A concept or REJECTED is corrected in place with the Edit tool, which the
# file-tool rules above allow; from the shell it may only be appended to.
# Each refusal says so, since "append-only" alone once read as "never
# corrected in place" and left wrong statements standing.
check_appendonly() {   # $1: one segment, $2: a file the shell may only append to
    local seg=$1 f=$2 name=${2##*/}
    local edit="correct it in place with the Edit tool"
    has "$seg" "(^|[^>])>[[:space:]]*$f" && deny "$name is only appended to from the shell, with '>>'; $edit."
    has "$seg" "$re_inplace" && deny "$name is not edited from the shell (sed -i, perl -i, truncate); $edit, or append with '>>'."
    if has "$seg" "$re_tee" && ! has "$seg" "$re_tee_append"; then
        deny "$name is only appended to from the shell, with 'tee -a'; $edit."
    fi
    # shellcheck disable=SC2206
    local t=($seg)
    case "${t[0]}" in
        cp|mv|install|*/cp|*/mv) [ "${t[${#t[@]}-1]}" = "$f" ] && deny "$name is never replaced; append with '>>', or $edit." ;;
    esac
    return 0
}

# find over the loop's memory with -delete, or -exec rm, unlink or mv: the
# same rule as rm, for a route rm's check does not see.
check_find() {   # $@: the tokens after 'find'
    local tok prev="" del=0
    for tok in "$@"; do
        case "$tok" in -delete) del=1 ;; esac
        case "$prev:$tok" in -exec:*rm|-exec:*unlink|-exec:*mv|-execdir:*rm|-execdir:*unlink|-execdir:*mv|-ok:*rm|-okdir:*rm) del=1 ;; esac
        prev=$tok
    done
    [ "$del" -eq 1 ] || return 0
    for tok in "$@"; do
        case "${tok%/}" in
            "$STATE"|"$NOTES"|"$REJECTED"|"$COMMITS"|"$TECHNIQUES"|"$TECHNIQUES"/*|"$DECISIONS"|"$DECISIONS"/*|"$STATE"/project.md)
                deny "the loop's memory is rewritten, added to or corrected, never deleted; find does not delete there either." ;;
        esac
    done
    return 0
}

check_rm() {   # $@: the tokens after 'rm'
    local recursive=0 skip=0 tok here=${cdir:-${cwd:-$REPO}}
    for tok in "$@"; do
        case "$tok" in
            --recursive) recursive=1 ;;
            --*) ;;                      # --force and --verbose hold an r too
            -*[rR]*) recursive=1 ;;
        esac
    done
    for tok in "$@"; do
        [ "$skip" -eq 1 ] && { skip=0; continue; }
        case "$tok" in
            -*) continue ;;
            '>'|'>>'|[0-9]'>'|[0-9]'>>') skip=1; continue ;;   # a redirection, its file the next word
            '>'*|[0-9]'>'*) continue ;;                        # one written together, as in 2>/dev/null
        esac
        # A relative path is where the command runs: `rm -rf mcomix` in the
        # checkout is the checkout's. One spelled through a variable is left
        # as it is, unread.
        case "$tok:$here" in
            /*|'~'*|*'$'*) ;;
            *) tok=$here/$tok
               while [[ "$tok" == *"/./"* ]]; do tok=${tok//\/.\//\/}; done
               tok=${tok%/.} ;;
        esac
        case "$tok" in
            "$NOTES"|"$REJECTED"|"$COMMITS"|"$TECHNIQUES"|"$TECHNIQUES"/*|"$DECISIONS"|"$DECISIONS"/*|"$STATE"/project.md)
                deny "the loop's memory is rewritten, added to or corrected, never deleted; a technique that proved wrong is corrected in place." ;;
        esac
        [ "$recursive" -eq 1 ] || continue
        case "$tok" in
            ..|../*|*/..|*/../*)
                deny "recursive rm of a path with '..' in it: name the directory itself." ;;
            # What failed tests and probes leave behind; the loop empties it at the end of an iteration.
            # The harness gives each session a scratchpad of its own under /tmp/claude-<uid>.
            "$SCRATCH"/?*|"$EXPORT_DIR"/export-?*|"$REPO"/test/tmp/?*|/tmp/claude-"$UID"/*/scratchpad/?*) ;;
            "$REPO"|"$REPO"/*|'~'|'~/'*|'$HOME'|'$HOME/'*|"$HOME"|"$HOME"/*|.|./|/*)
                deny "recursive rm only under $SCRATCH or the session's scratchpad, of an export, or of what is in $REPO/test/tmp; a worktree is removed with 'git worktree remove <path>'." ;;
        esac
    done
    return 0
}

# `git tag` lists when no name follows its options; a name makes a tag, even after
# --sort. --points-at, --contains and --merged list whatever else is there, and
# take a commit.
tag_only_lists() {   # $@: the tokens after 'git tag'
    while [ $# -gt 0 ]; do
        case "$1" in
            --sort=*|--format=*|--color|--color=*|--column|--column=*|--no-column|-i|--ignore-case|--omit-empty) ;;
            --points-at=*|--contains=*|--no-contains=*|--merged=*|--no-merged=*) ;;
            --points-at|--contains|--no-contains|--merged|--no-merged) [ $# -gt 1 ] && shift ;;
            [0-9]'>'*|'>'*) ;;   # a redirection, as in 2>/dev/null
            *) return 1 ;;
        esac
        shift
    done
}

# ------------------------------------------------------------------- git
check_git() {   # $@: the tokens after 'git'; $flat is in scope
    local sub="" t
    git_dir=""
    while [ $# -gt 0 ]; do
        t=$1; shift
        case "$t" in
            -C) git_dir=${1:-}; case "$git_dir" in /*) ;; *) git_dir=$HERE/$git_dir ;; esac; shift ;;
            -c|--git-dir|--work-tree|--namespace|--exec-path|--super-prefix) shift ;;  # global option with a value
            -*) ;;                                                                        # other global option
            *) sub=$t; break ;;
        esac
    done
    [ -z "$sub" ] && return 0
    if [ -n "$agent" ] && [ -e "$SWEEP/started" ]; then
        case "$sub" in
            log|show|diff|status|grep|blame|rev-parse|ls-files|ls-tree|cat-file|describe|shortlog|rev-list|merge-base|name-rev|for-each-ref) ;;
            *) deny "git $sub: an auditor changes nothing, so git is for reading (log, show, diff, grep, blame and the like)." ;;
        esac
    fi
    local args=" $* "
    local tok
    case "$sub" in
        stash)
            case "${1:-}" in
                list|show) ;;   # reading the stack changes nothing
                *) deny "git stash: the stash stack belongs to the repository and other sessions share it. Copy the file aside instead." ;;
            esac ;;
        push)
            deny "git push: what leaves this machine is the user's decision." ;;
        commit)
            # Noted below by its parent, which a second commit in the same
            # command does not have yet: it would be noted as the first again.
            commits=$((commits + 1))
            [ "$commits" -eq 1 ] \
                || deny "one git commit per Bash call: the guard notes each commit's parent and subject before the command runs, and a second commit's parent does not exist yet, so the first would be noted twice and the second never, and could not be amended. Make each commit in a call of its own."
            if [[ "$args" == *" --amend "* ]]; then
                target=$HERE
                [ -n "${git_dir:-}" ] && target=$git_dir
                head=$(git -C "$target" rev-parse -q --verify HEAD 2>/dev/null)
                amend_help="Fix a message the loop got wrong: its own unpushed newest commit with 'git commit --amend --only -F <file>'; any other with 'git notes append -F <file> <commit>'."
                has "$args" ' (--only|-o) ' || deny "git commit --amend changes only a message here, never content: add --only. $amend_help"
                [[ "$args" == *" -- "* ]] && deny "git commit --amend --only takes no paths: it corrects the message, not the tree. $amend_help"
                own=""
                if [ -n "$head" ] && [ -e "$COMMITS" ]; then
                    grep -qx "$head" "$COMMITS" && own=1
                    parent=$(git -C "$target" rev-parse -q --verify "HEAD^" 2>/dev/null)
                    subject=$(git -C "$target" log -1 --format=%s HEAD 2>/dev/null)
                    grep -qxF "$parent	$subject" "$COMMITS" && own=1
                fi
                [ -n "$own" ] \
                    || deny "HEAD is not a commit the loop made (no commit on its parent with its subject in $COMMITS); someone else's commit is never amended. $amend_help"
                [ -z "$(git -C "$target" branch -r --contains "$head" 2>/dev/null)" ] \
                    || deny "HEAD is on a remote branch already: pushed history is never rewritten. $amend_help"
            fi
            has "$args" ' (-[a-zA-Z]*[aipect][a-zA-Z]*|--all|--interactive|--patch|--edit|--reedit-message|--template)( |=)' \
                && deny "git commit -a/-i/-p/-e/-c/-t: stages other people's changes or waits on an editor. Name the files you stage; pass the message with -m or -F."
            has "$args" ' (-[a-zA-Z]*m|--message|-F|--file|-C|--reuse-message|--fixup|--squash|--no-edit)' \
                || deny "git commit without -m or -F opens an editor, which hangs the loop."
            # Recorded before it runs: the parent it will sit on and the subject it
            # will have. That is how an amend later tells the loop's own commit
            # from one the user made by hand, whatever the commit printed.
            ctarget=$HERE; [ -n "${git_dir:-}" ] && ctarget=$git_dir
            if [[ "$args" == *" --amend "* ]]; then
                cparent=$(git -C "$ctarget" rev-parse -q --verify "HEAD^" 2>/dev/null)
            else
                cparent=$(git -C "$ctarget" rev-parse -q --verify HEAD 2>/dev/null)
            fi
            csubject=$(printf '%s' "$raw_cmd" | python3 -S "$SKILL_DIR/scripts/commit-subject.py" "${cwd:-$REPO}")
            [ $? -eq 3 ] && deny "the guard cannot read this commit's message before the command runs (a command substitution, a variable set outside this command, or a file this command writes other than by heredoc), so it cannot note the commit as the loop's, and a wrong message could never be amended. Write the message file first, then commit with 'git commit -F /absolute/path' in a command of its own."
            [ -n "$cparent" ] && [ -n "$csubject" ] && noted=$cparent$'\t'$csubject
            ;;
        add)
            for tok in "$@"; do
                case "$tok" in
                    -A|--all|-u|--update|.|:/|./|'*'|-p|--patch|-i|--interactive|-e|--edit)
                        deny "git add $tok: name the files you stage; other people's changes are never staged, and interactive add waits on a terminal." ;;
                    -[a-zA-Z]*[Aupie]*) deny "git add $tok: name the files you stage." ;;
                esac
            done ;;
        switch)
            deny "git switch: what is checked out is the user's; the loop works on files, or in its own worktree." ;;
        checkout|restore)
            has "$args" ' (-b|-B|--orphan|--detach|-S|--staged) ' \
                && deny "git $sub -b/-B/--orphan/--detach/--staged: what is checked out and what is staged are the user's."
            if [[ "$args" == *" -- "* ]]; then
                local spec=${args##* -- }
                for tok in $spec; do
                    case "$tok" in
                        .|:/|'*'|./) deny "git $sub -- $tok discards every working-tree change; name the files." ;;
                    esac
                done
            else
                deny "git $sub <ref>: changes what the user has checked out. The sanctioned form restores a file: git checkout HEAD -- <file>."
            fi ;;
        reset)
            has "$args" ' (--hard|--merge|--keep|--soft) ' \
                && deny "git reset --hard/--merge/--keep/--soft discards or rewrites work."
            [[ "$args" == *" -- "* ]] || deny "git reset without a pathspec unstages or moves what the user has; use 'git reset -- <file>'." ;;
        clean)
            deny "git clean deletes other people's untracked files." ;;
        rebase)
            check_rebase "$@" ;;
        pull)
            deny "git pull merges or rebases BRANCH unchecked. Fetch, then fast-forward with 'git merge --ff-only origin/<BRANCH>' as state.sh prints it." ;;
        merge)
            if [[ "$args" == *" --ff-only "* ]]; then
                check_ff "$@"
            else
                [[ "$args" == *" --squash "* ]] \
                    || deny "git merge: a campaign lands as one squashed commit (git merge --squash loop/<campaign>), and BRANCH behind GitHub's branch is fast-forwarded to it (git merge --ff-only origin/<BRANCH>); nothing else is merged."
            fi ;;
        branch)
            has "$args" ' (-m|-M|--move|-c|-C|--copy|-f|--force|-u|--set-upstream-to|--unset-upstream|--edit-description) ' \
                && deny "git branch rename/force/upstream: branches other sessions may have are not touched."
            if has "$args" ' (-[a-zA-Z]*[dD][a-zA-Z]*|--delete) '; then
                for tok in "$@"; do
                    case "$tok" in
                        -*|loop/*) ;;
                        *) deny "git branch delete: only loop/* branches are the loop's ($tok is not)." ;;
                    esac
                done
            fi ;;
        worktree)
            case "$args" in
                *" remove "*)
                    # The loop's own: under .claude/worktrees/, on a loop/* branch -
                    # a campaign's, or a subagent's stream of commits that were
                    # cherry-picked onto the branch. Other sessions put worktrees
                    # there too (EnterWorktree), on branches of their own.
                    local wt="" seen=0 own_wt="only the loop's own worktrees, under $REPO/.claude/worktrees/ with a loop/* branch checked out, are its to remove"
                    for tok in "$@"; do
                        case "$tok" in
                            remove) seen=1 ;;
                            -*) ;;
                            *) [ "$seen" -eq 1 ] && { wt=$tok; break; } ;;
                        esac
                    done
                    case "$wt" in /*) ;; *) wt=${git_dir:-$HERE}/$wt ;; esac
                    while [[ "$wt" == */ ]]; do wt=${wt%/}; done
                    while [[ "$wt" == *"/./"* ]]; do wt=${wt//\/.\//\/}; done
                    case "$wt" in
                        "$REPO"/.claude/worktrees/*/*|*/../*) deny "git worktree remove $wt: $own_wt." ;;
                        "$REPO"/.claude/worktrees/?*) ;;
                        *) deny "git worktree remove $wt: $own_wt." ;;
                    esac
                    git -C "$REPO" worktree list --porcelain 2>/dev/null \
                        | awk -v w="worktree $wt" '$0 == w { f = 1; next } /^worktree / { f = 0 } f && /^branch refs\/heads\/loop\// { ok = 1 } END { exit !ok }' \
                        || deny "git worktree remove $wt: $own_wt." ;;
                *" prune "*|*" move "*|*" lock "*|*" unlock "*|*" repair "*)
                    deny "git worktree: worktrees you did not create are not yours to touch (prune/move/lock/unlock/repair)." ;;
            esac ;;
        tag)
            [ $# -eq 0 ] || has "$args" ' (-l|--list|-n[0-9]*) ' || tag_only_lists "$@" \
                || deny "git tag: releases are the user's. To read: -l, or options alone (--sort, --format, --points-at, --contains, --merged)." ;;
        remote)
            [ $# -eq 0 ] || has "$args" ' (-v|show|get-url) ' \
                || deny "git remote: remotes are the user's." ;;
        config)
            has "$args" ' (--get|--get-all|--get-regexp|--list|-l) ' \
                || deny "git config writes are the user's; read with --get or --list." ;;
        reflog)
            has "$args" ' (expire|delete|drop) ' && deny "git reflog expire/delete: history is not pruned." ;;
        gc|prune|filter-branch|filter-repo|replace|update-ref|symbolic-ref|commit-tree|fast-import|submodule)
            deny "git $sub: history and repository state are the user's." ;;
        revert)
            has "$args" ' (--no-edit|--no-commit|-n|--abort|--quit) ' \
                || deny "git revert without --no-edit opens an editor (-n, --no-commit, leaves the commit to you)." ;;
        cherry-pick)
            has "$args" ' (-e|--edit) ' && deny "git cherry-pick -e opens an editor." ;;
        notes)
            case " $* " in
                *" append "*)
                    has " $* " ' (-m|-F|--message|--file)' \
                        || deny "git notes append without -m or -F opens an editor." ;;
                *" show "*|*" list "*|" "|"  ") ;;
                *) deny "git notes: only 'append' (with -m or -F), 'show' and 'list'; a note is never removed or rewritten." ;;
            esac ;;
        rm)
            for tok in "$@"; do
                case "$tok" in
                    .|:/|'*'|./) deny "git rm $tok: name the files." ;;
                esac
            done ;;
    esac
    return 0
}

# A rebase rewrites a branch, so only the loop's own unpushed one: a loop/*
# branch checked out in a worktree of its own under .claude/worktrees/, whose
# HEAD no remote branch contains. That covers a campaign, a contributor's pull
# request whose head moved under the loop's fix-ups (rebase --onto), and main's
# unpushed commits replayed onto origin/main after a squash-merge on GitHub.
# Main and anything pushed stay as they are.
check_rebase() {   # $@: the tokens after 'rebase'
    local args=" $* " target=${git_dir:-$HERE} branch gd
    local own="git rebase: only the loop's own unpushed branch is rebased, a loop/* branch checked out in a worktree of its own: 'git -C $REPO/.claude/worktrees/<name> rebase [--onto <new base>] <upstream>'. Nothing of the user's is rebased"
    has "$args" ' (-i|--interactive|--root|--edit-todo) ' && deny "no interactive or root rebase."
    has "$args" ' (-x[^ ]*|--exec(=[^ ]*)?) ' && deny "git rebase --exec runs commands this guard does not see; run them after the rebase."
    has "$args" ' --update-refs ' && deny "git rebase --update-refs moves other branches, BRANCH among them."
    while [[ "$target" == */ ]]; do target=${target%/}; done
    while [[ "$target" == *"/./"* ]]; do target=${target//\/.\//\/}; done
    case "$target" in
        "$REPO"/.claude/worktrees/*/*|*/../*) deny "$own ($target is not such a worktree)." ;;
        "$REPO"/.claude/worktrees/?*) ;;
        *) deny "$own ($target is not such a worktree)." ;;
    esac
    # Mid-rebase HEAD is detached, and git keeps the branch's name aside.
    branch=$(git -C "$target" symbolic-ref -q HEAD 2>/dev/null) || {
        gd=$(git -C "$target" rev-parse --absolute-git-dir 2>/dev/null)
        branch=$(cat "$gd/rebase-merge/head-name" "$gd/rebase-apply/head-name" 2>/dev/null | head -1)
    }
    case "$branch" in
        refs/heads/loop/?*) ;;
        *) deny "$own (${target#"$REPO"/} has ${branch:-no branch} checked out)." ;;
    esac
    if ! has "$args" ' (--continue|--abort|--skip|--quit|--show-current-patch) '; then
        [ -z "$(git -C "$target" branch -r --contains HEAD 2>/dev/null)" ] \
            || deny "$own: ${branch#refs/heads/} is on GitHub already, and pushed history is never rewritten."
        # rebase.updateRefs set by the user would move BRANCH when its tip lies in the range.
        [ "$(git -C "$target" config --bool --get rebase.updateRefs 2>/dev/null)" = true ] \
            && ! has "$args" ' --no-update-refs ' \
            && deny "git rebase: this repository sets rebase.updateRefs, which moves other branches, BRANCH among them; add --no-update-refs."
    fi
    return 0
}

# The one merge besides a campaign's: BRANCH, in the checkout, fast-forwarded to
# GitHub's branch of the same name as the last fetch left it, while the tree is
# clean. A branch that has diverged from it is the user's to settle.
check_ff() {   # $@: the tokens after 'merge'
    local t ref="" branch target=${git_dir:-$HERE}
    [ -z "$agent" ] || deny "git merge: BRANCH moves in the main thread only."
    [ "$target" = "$REPO" ] || [ "$target" = "$REPO/" ] \
        || deny "git merge --ff-only: only BRANCH, in $REPO, is fast-forwarded."
    for t in "$@"; do
        case "$t" in
            --ff-only|-q|--quiet|-n|--no-stat|--stat|--no-edit) ;;
            -*) deny "git merge --ff-only $t: the fast-forward takes no other option." ;;
            [0-9]'>'*|'>'*) ;;
            *) [ -z "$ref" ] || deny "git merge --ff-only: one ref, origin/<BRANCH>."; ref=$t ;;
        esac
    done
    branch=$(git -C "$REPO" symbolic-ref --short -q HEAD 2>/dev/null) \
        || deny "git merge --ff-only: HEAD is detached, so there is no BRANCH to fast-forward."
    case "$ref" in
        "origin/$branch"|"refs/remotes/origin/$branch") ;;
        *) deny "git merge --ff-only $ref: BRANCH ($branch) is fast-forwarded only to GitHub's branch of its name, origin/$branch, fetched first as state.sh prints it." ;;
    esac
    [ -z "$(git -C "$REPO" status --porcelain 2>/dev/null)" ] \
        || deny "git merge --ff-only: the tree is not clean, and what is in it is someone's work in progress. Leave BRANCH where it is; work in a loop/* worktree made from origin/$branch, and ask under Questions for the user."
    git -C "$REPO" merge-base --is-ancestor "$ref" HEAD 2>/dev/null \
        && deny "git merge --ff-only $ref: $branch already holds $ref; nothing to fast-forward."
    git -C "$REPO" merge-base --is-ancestor HEAD "$ref" 2>/dev/null \
        || deny "git merge --ff-only $ref: $branch has commits $ref lacks (diverged), or $ref is not fetched. A diverged branch is the user's to settle: commit nothing on it, work in a loop/* worktree made from $ref, and ask under Questions for the user."
    return 0
}

check_gh() {   # $@: the tokens after 'gh'. Reading is the loop's; of what reaches GitHub, only the issues and project config.sh names.
    local sub=${1:-} act=${2:-}
    case "$sub" in
        ""|--version|version|help|status|search) return 0 ;;
        auth)     [ "$act" = status ] && return 0 ;;
        run)      case "$act" in list|view|download) return 0 ;; esac ;;   # not watch: it blocks past the tool's timeout
        pr)       case "$act" in list|view|diff|checks|status) return 0 ;; esac ;;
        issue)    case "$act" in
                      list|view|status) return 0 ;;
                      create|edit|comment|close|reopen) shift 2; check_gh_issue "$act" "$@"; return 0 ;;
                  esac ;;
        project)  case "$act" in
                      list|view|item-list|field-list) return 0 ;;
                      item-add|item-edit|field-create) shift 2; check_gh_project "$act" "$@"; return 0 ;;
                  esac ;;
        label)    [ "$act" = list ] && return 0 ;;
        release)  case "$act" in list|view|download) return 0 ;; esac ;;
        repo)     [ "$act" = view ] && return 0 ;;
        workflow) case "$act" in list|view) return 0 ;; esac ;;
        variable) [ "$act" = list ] && return 0 ;;
        attestation) [ "$act" = verify ] && return 0 ;;
        api)
            if [ "$act" = graphql ]; then
                # Always a POST, but a query only reads: some reads (Discussions
                # categories) exist only there. The query is read from the raw
                # command, since quoted text is blanked above.
                has " $* " ' --input[ =]| (-F|--field)[ =]?[A-Za-z_]+=@' \
                    && deny "gh api graphql: give the query inline (-f query='query { ... }'), so the guard can read it."
                has "$raw_cmd" '(^|[^A-Za-z0-9_])mutation([^A-Za-z0-9_]|$)' \
                    && deny "gh api graphql: a mutation writes to GitHub, which is the user's; the loop sends queries only, and writes through gh issue and gh project. Sub-issues: gh issue edit <n> --repo <ISSUES_REPO> --add-sub-issue <m> (or --remove-sub-issue), gh issue create --parent <n>."
                return 0
            fi
            # A field makes it a POST, unless the method is given as GET: then
            # the fields are the query. gh takes the method in either case.
            if ! has " ${*^^} " ' (-X|--METHOD)[ =]?(POST|PUT|PATCH|DELETE)'; then
                has " $* " ' (-X|--method)[ =]?GET ' && return 0
                has " $* " ' (-f|-F|--field|--raw-field|--input)[ =]' || return 0
            fi ;;
    esac
    deny "gh $sub $act: the loop only reads GitHub (run, pr, issue, release, project, label: list and view; variable list; attestation verify; api GET; api graphql with a query) and writes only what state/config.sh allows (issues of ISSUES_REPO; items and fields of ISSUES_PROJECT); the rest of what reaches GitHub is the user's."
}

check_gh_issue() {   # $1: create|edit|comment|close|reopen, then its arguments
    local act=$1 t v r named=""
    shift
    [ -z "$agent" ] || deny "gh issue $act: what the loop posts is public, and goes through the main thread. Report it there."
    [ -n "$ISSUES_REPO" ] \
        || deny "gh issue $act: $STATE/config.sh names no ISSUES_REPO, so issues are the user's. Prepare the commands for the user under 'Questions for the user'."
    while [ $# -gt 0 ]; do
        t=$1; shift
        case "$t" in
            -R|--repo) v=${1:-}; shift ;;
            --repo=*) v=${t#--repo=} ;;
            -R?*) v=${t#-R} ;;
            -p|--project|--project=*|--add-project|--add-project=*|--remove-project|--remove-project=*)
                deny "gh issue $act $t: a project is named by its title here, which the guard cannot match to ISSUES_PROJECT; add the issue with 'gh project item-add <number> --owner <owner> --url <issue>'." ;;
            --delete-last)
                deny "gh issue comment --delete-last: what was posted is corrected (--edit-last), never deleted; the comment may be the user's own." ;;
            --parent|--add-sub-issue|--remove-sub-issue|--duplicate-of|--parent=*|--add-sub-issue=*|--remove-sub-issue=*|--duplicate-of=*)
                case "$t" in *=*) v=${t#*=}; t=${t%%=*} ;; *) v=${1:-}; shift ;; esac
                for r in ${v//,/ }; do   # numbers, or URLs of issues in ISSUES_REPO
                    case "$r" in
                        [0-9]|[0-9]*[0-9]) [[ "$r" == *[!0-9]* ]] || continue ;;
                        "https://github.com/$ISSUES_REPO/issues/"[0-9]*) [[ "${r##*/}" == *[!0-9]* ]] || continue ;;
                    esac
                    deny "gh issue $act $t $r: name an issue of $ISSUES_REPO (ISSUES_REPO) by its number or its URL."
                done
                continue ;;
            *) continue ;;
        esac
        [ "$v" = "$ISSUES_REPO" ] || deny "gh issue $act --repo $v: the loop writes only the issues of $ISSUES_REPO (ISSUES_REPO)."
        named=1
    done
    [ -n "$named" ] || deny "gh issue $act: name the repository, --repo $ISSUES_REPO; without it gh picks one from the checkout's remotes."
}

check_gh_project() {   # $1: item-add|item-edit|field-create, then its arguments
    local act=$1 t v named="" owner=${ISSUES_PROJECT%/*} number=${ISSUES_PROJECT##*/}
    shift
    [ -z "$agent" ] || deny "gh project $act: what the loop posts is public, and goes through the main thread. Report it there."
    [ -n "$ISSUES_PROJECT" ] \
        || deny "gh project $act: $STATE/config.sh names no ISSUES_PROJECT, so projects are the user's. Prepare the commands for the user under 'Questions for the user'."
    case " $* " in
        *" --project-id "*|*" --project-id="*)
            deny "gh project $act --project-id: a node ID the guard cannot match to ISSUES_PROJECT; name the project, the item and the field instead: 'gh project item-edit $number --owner $owner --url <issue url> --field Status --value \"In Progress\"'." ;;
    esac
    [ "${1:-}" = "$number" ] \
        || deny "gh project $act: the project's number comes first, as 'gh project $act $number --owner $owner'; the loop writes only project $ISSUES_PROJECT (ISSUES_PROJECT)."
    shift
    while [ $# -gt 0 ]; do
        t=$1; shift
        case "$t" in
            --owner) v=${1:-}; shift ;;
            --owner=*) v=${t#--owner=} ;;
            *) continue ;;
        esac
        [ "$v" = "$owner" ] || deny "gh project $act --owner $v: the loop writes only project $ISSUES_PROJECT (ISSUES_PROJECT)."
        named=1
    done
    [ -n "$named" ] || deny "gh project $act: name the owner, as 'gh project $act $number --owner $owner'."
}

# The bundle and the sweep's records are the main thread's: a subagent reports
# to it and writes under SCRATCH. This reads the command text, so it catches the
# slip, not a determined way round.
check_subagent() {   # $1: one segment of a subagent's command
    local rest=${1//[\"\']/}
    case " $rest " in
        *okf.py*" ruling "*|*okf.py*" verified "*|*okf.py*" index "*)
            deny "the bundle is the main thread's: report the ruling or the check to it." ;;
        *sweep.sh*)
            deny "sweep.sh is the main thread's: an auditor reports by writing its report." ;;
    esac
    # shellcheck disable=SC2206
    local t=($rest)
    case "${t[0]:-}" in
        cp|install|*/cp|*/install)
            case "${t[${#t[@]}-1]}" in
                "$SCRATCH"/*) ;;
                "$STATE"/*) deny "a subagent writes nothing in the bundle: it reports to the main thread. Its own files go under $SCRATCH." ;;
            esac ;;
    esac
    rest=${rest//"$SCRATCH/"/}
    [[ "$rest" == *"$STATE/"* ]] || return 0
    if has "$rest" ">[[:space:]]*$STATE/|(^|[[:space:]])(tee|truncate|rm|mv)[[:space:]][^|;&]*$STATE/|(^|[[:space:]])(sed|perl)[[:space:]]+-[A-Za-z]*i[^|;&]*$STATE/"; then
        deny "a subagent writes nothing in the bundle: it reports to the main thread. Its own files go under $SCRATCH."
    fi
    return 0
}

# The commit check_git lets through, written to commits.log once every
# segment has passed, so that a command refused later leaves no note.
commits=0 noted=""

# Split on command separators and substitutions; inspect every segment.
nl=$'\n'
split=${flat//&&/$nl}; split=${split//||/$nl}; split=${split//;/$nl}; split=${split//|/$nl}
# What follows a `)`, or the `(` of a call such as `open(` in a script on -c,
# goes on with the arguments of the command around it, not a command of its
# own: its first word is marked ($cont), so that a path there, such as
# `diff <(git show ...) STATE/x.py`, is not read as a script being run. The
# rules over every word still apply to it.
cont=$'\001'
re_call='([]A-Za-z0-9_.\\])\('        # a name, an index or a backslash before it
while [[ "$split" =~ $re_call ]]; do
    split=${split/"${BASH_REMATCH[0]}"/"${BASH_REMATCH[1]}"$nl$cont}
done
split=${split//\$(/$nl}; split=${split//\`/$nl}; split=${split//(/$nl}; split=${split//)/$nl$cont}
mapfile -t segs <<< "$split"
outer_timeout=0
has "${segs[0]}" '(^|[[:space:]])timeout[[:space:]].*[[:space:]](sh|bash|dash|zsh)[[:space:]]+(-[a-z]*c)' && outer_timeout=1
# The display a segment draws on: under xvfb-run, with Wayland ruled out (on a
# Wayland desktop GTK takes the session's compositor before Xvfb's DISPLAY), or
# with neither display at all. A shell's -c run under xvfb-run lends its
# segments the outer xvfb-run.
outer_xvfb=0 outer_nowayland=0 outer_sealed=0 cdir=""
# The same for sealed.sh, which hides the user's real data from what it runs.
re_sealed_c="(^|[[:space:]])${SEALED//./\\.}[[:space:]].*[[:space:]](sh|bash|dash|zsh)[[:space:]]+(-[a-z]*c)"
re_shell_c='(^|[[:space:]])xvfb-run[[:space:]].*[[:space:]](sh|bash|dash|zsh)[[:space:]]+(-[a-z]*c)'
re_nowayland='GDK_BACKEND=x11|(^|[[:space:]])-u[[:space:]]*WAYLAND_DISPLAY|--unset=WAYLAND_DISPLAY|(^|[[:space:]])WAYLAND_DISPLAY=([[:space:]]|$)'
# What a Python run imports that opens dialogs and windows: mcomix, or the test
# package that builds on it.
re_imports="(^|[^A-Za-z0-9_.])(import|from)[[:space:]]+(mcomix|test)([.[:space:],;\"']|\$)|(import_module|__import__)\\([\"'](mcomix|test)"
# The regex finds the words anywhere in the command or the script it runs;
# python-imports.py, run only then, tells the import a Python run makes from
# the same words as data (a grep pattern, a test file a heredoc writes, a
# replacement's search text). Its answer for the command is kept for the
# command's other segments; anything but its "no" counts as an import.
py_imports_code="" py_imports_script=""
imports_mcomix() {   # code (what a run takes on -c or stdin) | script (one the command writes first) | file <script>
    if [ "$1" = file ]; then
        python3 -S "$SKILL_DIR/scripts/python-imports.py" file "$2" >/dev/null 2>&1
        [ $? -ne 1 ]; return
    fi
    local v=py_imports_$1
    if [ -z "${!v}" ]; then
        printf '%s' "$raw_cmd" | python3 -S "$SKILL_DIR/scripts/python-imports.py" "$1" >/dev/null 2>&1
        if [ $? -eq 1 ]; then printf -v "$v" no; else printf -v "$v" yes; fi
    fi
    [ "${!v}" = yes ]
}
unsealed="this runs the code under test, and that goes through $SEALED, which hides the user's real MComix data, configuration and cache from it: tests the loop wrote and ran once replaced the user's bookmarks, from Python, where this guard cannot see. Prefix the command: '$SEALED env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -d -s \"-screen 0 1280x1024x24\" timeout -k 5 60 python3 ...'. Sealed: the suite, a probe, any script under $STATE, mutmut, MComix and Wine; gates.sh seals its own runs."
for seg in "${segs[@]}"; do
    in_args=0
    [[ "$seg" == "$cont"* ]] && { in_args=1; seg=${seg#"$cont"}; }
    # Words as the shell passes them on, quotes removed: `bash -c 'git push'`
    # runs git, and `git add '*'` stages everything.
    # shellcheck disable=SC2206
    toks=(${seg//[\"\']/})
    [ ${#toks[@]} -eq 0 ] && continue

    [ -n "$agent" ] && check_subagent "$seg"
    [[ "$seg" == *"$REJECTED"* ]] && check_appendonly "$seg" "$REJECTED"
    if [[ "$seg" == *"$TECHNIQUES/"* ]]; then
        if has "$seg" "$TECHNIQUES/[A-Za-z0-9_.-]+\.md"; then
            tf=${BASH_REMATCH[0]}
            [ -e "$tf" ] && check_appendonly "$seg" "$tf"
        fi
    fi
    if [[ "$seg" == *"$DECISIONS"* ]] && { has "$seg" "$re_inplace" || has "$seg" "(>|tee|perl|cp|mv|install)[^|;&]*$DECISIONS"; }; then
        deny "rulings are written only by okf.py ruling, and never changed."
    fi
    case "$seg" in
        *okf.py*" confirm"*) deny "confirming a ruling is the user's (okf.py confirm, from their own terminal)." ;;
    esac
    if [[ "$seg" == *"$COMMITS"* ]] && has "$seg" "(>|tee|sed|perl|truncate|cp|mv|install|rm)[^|;&]*$COMMITS"; then
        deny "commits.log is written only by the guard, as it lets a commit through."
    fi

    # Suite, probes and mypy carry their own timeout; the tool's timeout hides a hang.
    # What runs is the command word, past the wrappers that start another
    # command (assignments, env, nice, timeout, xvfb-run, a shell's -c); the
    # same word as an argument, a pattern or a file name runs nothing.
    needs_timeout=0; has_timeout=$outer_timeout; wrapper=""
    on_xvfb=$outer_xvfb no_wayland=$outer_nowayland no_display=0 pythonpath=0
    sealed=$outer_sealed needs_seal=0 mask=0 headless=0
    if has "$seg" "$re_shell_c"; then
        outer_xvfb=1
        has "$seg" "$re_nowayland" && outer_nowayland=1
    fi
    has "$seg" "$re_sealed_c" && outer_sealed=1
    for ((i = in_args ? ${#toks[@]} : 0; i < ${#toks[@]}; i++)); do
        t=${toks[i]//[\"\']/}
        case "$t" in
            [A-Za-z_]*=*)
                case "$t" in
                    GDK_BACKEND=x11|WAYLAND_DISPLAY=) no_wayland=1 ;;
                    DISPLAY=) no_display=1 ;;
                    PYTHONPATH=*) pythonpath=1 ;;
                    WLR_BACKENDS=headless) headless=1 ;;
                esac
                continue ;;
            env|*/env) wrapper=env; continue ;;
            nice|*/nice) wrapper=nice; continue ;;
            nohup|stdbuf|exec|command|time) wrapper=other; continue ;;
            dbus-run-session|*/dbus-run-session)
                # The bus daemon hands its environment to every service it
                # starts: around xvfb-run, a print portal it started had the
                # session's display, where its dialog could open.
                { [ "$no_wayland" -eq 1 ] && { [ "$on_xvfb" -eq 1 ] || [ "$no_display" -eq 1 ]; }; } \
                    || deny "dbus-run-session hands the session's display to every service its bus starts, and a print portal started that way could open on the user's screen. Put the bus inside Xvfb: 'env -u DISPLAY -u WAYLAND_DISPLAY xvfb-run -d -s \"-screen 0 1280x1024x24\" dbus-run-session -- timeout -k 5 60 python3 ...' (the technique \"Probes\")."
                wrapper=other; continue ;;
            timeout|*/timeout) wrapper=timeout; has_timeout=1; continue ;;
            xvfb-run|*/xvfb-run) wrapper=xvfb-run; needs_timeout=1; on_xvfb=1; continue ;;
            sh|bash|dash|zsh|*/sh|*/bash|*/dash|*/zsh) wrapper=shell; continue ;;
            */sealed.sh) [ "$t" = "$SEALED" ] || [ "$t" -ef "$SEALED" ] && sealed=1; wrapper=sealed; continue ;;
            taskset|*/taskset) wrapper=taskset; mask=1; continue ;;   # taskset [options] <mask or list> <command>
            cage|*/cage|sway|*/sway)
                # A compositor for a probe. Without the headless backend it opens a
                # window on the user's desktop or takes the seat; sway's config,
                # which starts the probe, is not read here, so both are sealed.
                case "${toks[i + 1]:-}" in -v|--version|-h|--help) break ;; esac
                [ "$headless" -eq 1 ] \
                    || deny "a compositor for a probe runs headless, off the user's desktop: 'env -u DISPLAY -u WAYLAND_DISPLAY WLR_BACKENDS=headless WLR_RENDERER=pixman WLR_LIBINPUT_NO_DEVICES=1 ... cage -- <command>' (the technique \"A Wayland compositor for a probe\")."
                [ "$sealed" -eq 1 ] || deny "$unsealed"
                needs_timeout=1; on_xvfb=1 no_wayland=1
                case "$t" in *cage) wrapper=cage; continue ;; esac ;;   # cage [options] [--] <command>
            -*)
                if [ "$wrapper" = env ]; then
                    case "$t" in -u) u=${toks[i + 1]:-} ;; -u*) u=${t#-u} ;; --unset=*) u=${t#--unset=} ;; *) u="" ;; esac
                    case "${u//[\"\']/}" in WAYLAND_DISPLAY) no_wayland=1 ;; DISPLAY) no_display=1 ;; esac
                fi
                case "$wrapper $t" in
                    "env -u"|"env -C"|"env -S"|"nice -n"|"timeout -k"|"timeout -s"|"cage -m"|"xvfb-run -"[nsefpw]) ((i++)) ;;
                esac
                [ -n "$wrapper" ] && continue ;;
            *)
                if [ "$wrapper" = timeout ] && [[ "$t" =~ ^[0-9.]+[smhd]?$ ]]; then wrapper=other; continue; fi
                if [ "$wrapper" = taskset ] && [ "$mask" -eq 1 ]; then mask=0; continue; fi
                # The rest of -s "-screen 0 1280x1024x24 +extension GLX" where its
                # quotes were kept, inside a shell's -c: not the command xvfb-run
                # starts, which is never a number or in capitals.
                if [ "$wrapper" = xvfb-run ] && [[ "$t" =~ ^(\+.*|[0-9]+(x[0-9]+)*|[A-Z][A-Z0-9_-]*)$ ]]; then continue; fi ;;
        esac
        break
    done
    word=${toks[i]:-}; word=${word//[\"\']/}
    case "$word" in
        pytest|*/pytest|mypy|*/mypy) needs_timeout=1 ;;
        python|python3|python3.*|*/python|*/python3|*/python3.*)
            for ((j = i + 1; j < ${#toks[@]}; j++)); do
                a=${toks[j]//[\"\']/}
                case "$a" in
                    -m) a=${toks[j + 1]:-}; case "${a//[\"\']/}" in pytest|mypy) needs_timeout=1 ;; esac; break ;;
                    -mpytest|-mmypy) needs_timeout=1; break ;;
                    -W|-X) ((j++)) ;;
                    -*) ;;
                    *) break ;;
                esac
            done ;;
    esac
    if [ "$needs_timeout" -eq 1 ] && [ "$has_timeout" -eq 0 ]; then
        deny "wrap it in 'timeout -k 5 <seconds>' (60 for the suite or a probe, 120 for mypy), under xvfb-run directly before the Python run, so that xvfb-run cleans up after a hang; or use gates.sh. The tool's own timeout backgrounds a hang instead of surfacing it."
    fi

    # Nothing reaches the user's screen. A Python run that imports mcomix opens
    # dialogs even when it builds no window (an encrypted archive asks for its
    # password), and wine draws where DISPLAY points. Known by the command, the
    # script it names, or the code it passes on -c or stdin.
    case "$word" in
        sudo|*/sudo|doas|*/doas|pkexec|*/pkexec)
            deny "no sudo." ;;
        cd)
            d=${toks[i + 1]:-}; d=${d//[\"\']/}
            case "$d" in /*) cdir=$d ;; ""|-*) ;; *) cdir=${cdir:-${cwd:-$REPO}}/$d ;; esac ;;
        pytest|*/pytest|py.test|python|python3|python3.*|*/python|*/python3|*/python3.*)
            gui=$pythonpath script="" code=1
            case "$word" in *pytest|py.test) gui=1 code=0 ;; esac
            for ((j = i + 1; gui == 0 && j < ${#toks[@]}; j++)); do
                a=${toks[j]//[\"\']/}
                case "$a" in
                    -m) a=${toks[j + 1]:-}; a=${a//[\"\']/}; code=0
                        case "$a" in pytest|pytest.*|mcomix|mcomix.*|test|test.*) gui=1 ;; mutmut) needs_seal=1 ;; esac; break ;;
                    -m?*) a=${a#-m}; code=0
                        case "$a" in pytest|pytest.*|mcomix|mcomix.*|test|test.*) gui=1 ;; mutmut) needs_seal=1 ;; esac; break ;;
                    -c|-[A-Za-z]*c|-) break ;;
                    -W|-X) ((j++)) ;;
                    -*|[0-9]'<'*|[0-9]'>'*|'<'*|'>'*) ;;
                    *) script=$a code=0; break ;;
                esac
            done
            if [ "$gui" -eq 0 ] && [ "$code" -eq 1 ]; then
                has "$raw_cmd" "$re_imports" && imports_mcomix code && gui=1
            fi
            if [ -n "$script" ]; then
                case "$script" in
                    /*) ;;
                    '~/'*) script=$HOME/${script#'~/'} ;;
                    *) script=${cdir:-${cwd:-$REPO}}/$script ;;
                esac
                [[ "$script" == */../* ]] && script=$(realpath -ms -- "$script")
                # A probe, or a script the loop keeps beside its probes.
                case "$script" in "$STATE"/*) needs_seal=1 ;; esac
            fi
            if [ "$gui" -eq 0 ] && [ -n "$script" ]; then
                # A script this same command writes first is read from the command.
                if [ -f "$script" ]; then grep -qE "$re_imports" "$script" 2>/dev/null && imports_mcomix file "$script" && gui=1
                else has "$raw_cmd" "$re_imports" && imports_mcomix script && gui=1; fi
            fi
            [ "$gui" -eq 1 ] && needs_seal=1
            [ "$needs_seal" -eq 1 ] && [ "$sealed" -eq 0 ] && deny "$unsealed"
            if [ "$gui" -eq 1 ] && ! { [ "$no_wayland" -eq 1 ] && { [ "$on_xvfb" -eq 1 ] || [ "$no_display" -eq 1 ]; }; }; then
                deny "a Python run that imports mcomix (the suite, a probe, a script over test/files) runs under 'env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -d -s \"-screen 0 1280x1024x24\"', even when it builds no window: an encrypted archive asks for its password in a dialog of its own, and on a Wayland desktop GTK opens on the session's compositor unless told otherwise. A sweep auditor's plain python3 once put five such dialogs on the user's screen."
            fi ;;
        wine|wine64|*/wine|*/wine64)
            [ "$sealed" -eq 1 ] || deny "$unsealed"
            [ "$on_xvfb" -eq 1 ] || [ "$no_display" -eq 1 ] \
                || deny "wine draws on the user's display: run it under 'xvfb-run -d' (the technique \"The test suite under Wine\")." ;;
        mutmut|*/mutmut|"$STATE"/*.sh|"$STATE"/*.py)
            [ "$sealed" -eq 1 ] || deny "$unsealed" ;;
        mcomix|*/mcomix)
            [ "$sealed" -eq 1 ] || deny "$unsealed"
            { [ "$no_wayland" -eq 1 ] && { [ "$on_xvfb" -eq 1 ] || [ "$no_display" -eq 1 ]; }; } \
                || deny "MComix runs under 'env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -d -s \"-screen 0 1280x1024x24\"', never on the user's screen." ;;
    esac

    for ((i = 0; i < ${#toks[@]}; i++)); do
        case "${toks[$i]}" in
            git|*/git) check_git "${toks[@]:$((i + 1))}" ;;
            rm|/bin/rm|/usr/bin/rm|unlink|/bin/unlink|/usr/bin/unlink) check_rm "${toks[@]:$((i + 1))}" ;;
            find|*/find) check_find "${toks[@]:$((i + 1))}" ;;
            gh|*/gh) check_gh "${toks[@]:$((i + 1))}" ;;
        esac
    done
done
if [ -n "$noted" ]; then
    mkdir -p "$(dirname "$COMMITS")"
    printf '%s\n' "$noted" >> "$COMMITS"
fi
exit 0
