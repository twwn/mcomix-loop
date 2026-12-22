#!/usr/bin/env bash
# scratch-clean.sh [--dry-run] [--days N]
#
# Removes top-level entries of the scratch directory that nothing still names
# and that have not changed for N days of work (default 7). An entry is kept when:
#   - it is one of the files the loop's scripts write there ($kept below);
#   - its name follows "scratch/" or "SCRATCH/" in the notes, iteration.txt, a
#     technique, a probe, a ruling, the rejection register, SKILL.md, sweep.md,
#     reference.md, a script, or a .md file under scratch that one of these
#     names; or its name holds a dot, underscore or digit and appears there as
#     a word (a file a technique names bare);
#   - any file inside it changed within the last N days of work.
# An export (export-*) unchanged for a day goes whatever names it.
#
# A day of work is a date on which some entry here last changed, so a loop that
# was halted for weeks finds its files where it left them. With fewer than N
# such dates nothing goes. Mutation-testing runs leave folders the tests made
# unreadable, so each entry is made writable first.
#
# state.sh runs it at the start of an iteration.
set -u
case "$0" in */*) . "${0%/*}/paths.sh" ;; *) . ./paths.sh ;; esac

usage="usage: scratch-clean.sh [--dry-run] [--days N]"
dry=""; days=7
while [ $# -gt 0 ]; do
    case $1 in
        --dry-run) dry=1 ;;
        --days) days=${2:-}; shift ;;
        *) echo "$usage" >&2; exit 2 ;;
    esac
    shift
done
[[ "$days" =~ ^[1-9][0-9]*$ ]] || { echo "$usage (N from 1)" >&2; exit 2; }
[ -d "${SCRATCH:?}" ] && cd "$SCRATCH" || exit 0

# What gates.sh, state.sh, sweep.sh, stop-check.sh, statusline.sh and the guard write.
kept='^(pytest|flake8|mypy|floors|floors-[0-9]+|slow[.-][0-9.]+)\.txt$|^slow.*\.(rc|failed)$|^gates(\.stamp|-kept|-index\..*|-side\..*)$'
kept+='|^(okf-checked(\.new)?|okf-blocks|usage.*|github\.since|sessions|sweep|census|logs|lock-waits\.log|iteration\.txt|state-output\..*|mypy-cache|floorsenv)$'

corpus=$(mktemp) names=$(mktemp) hits=$(mktemp) || exit 2
trap 'rm -f "$corpus" "$names" "$hits"' EXIT
{
    cat "$NOTES" "$REJECTED" iteration.txt "$SKILL_DIR"/SKILL.md "$SKILL_DIR"/sweep.md "$SKILL_DIR"/reference.md 2>/dev/null
    find "$TECHNIQUES" "$DECISIONS" "$STATE"/probes "$SKILL_DIR"/scripts -type f -size -512k \
        \( -name '*.md' -o -name '*.py' -o -name '*.sh' \) -exec cat {} + 2>/dev/null
} > "$corpus"
# A plan or backlog kept in scratch names files of its own.
grep -oaE '(scratch|SCRATCH)/[A-Za-z0-9_./+-]+\.md' "$corpus" | sed 's#^[^/]*/##' | grep -v '\.\.' | sort -u \
    | while IFS= read -r f; do cat -- "./$f" 2>/dev/null; done > "$hits"
cat "$hits" >> "$corpus"

find . -mindepth 1 -maxdepth 1 -printf '%f\n' > "$names"
# A name that ends a sentence brings its full stop along.
grep -oaE '(scratch|SCRATCH)/[A-Za-z0-9_.+-]+' "$corpus" | sed 's#^[^/]*/##; p; s#[.-]*$##' > "$hits"
grep -oaFwf "$names" "$corpus" | grep -E '[._0-9]' >> "$hits"
sort -u -o "$hits" "$hits"

since=$(find . -mindepth 1 -maxdepth 1 -printf '%TY-%Tm-%Td\n' | sort -ru | sed -n "${days}p")
freed=0; n=0
while IFS= read -r e; do
    case $e in
        export-*) [ -z "$(find "./$e" -newermt '1 day ago' -print -quit 2>/dev/null)" ] || continue ;;
        *)
            [ -n "$since" ] || continue
            [[ $e =~ $kept ]] && continue
            grep -qxF -- "$e" "$hits" && continue
            [ -n "$(find "./$e" -newermt "$since" -print -quit 2>/dev/null)" ] && continue ;;
    esac
    kb=$(du -sk -- "./$e" 2>/dev/null | cut -f1)
    freed=$((freed + ${kb:-0})); n=$((n + 1))
    if [ -n "$dry" ]; then
        printf '%8d kB  %s\n' "${kb:-0}" "$e"
    else
        chmod -R u+rwx -- "./${e:?}" 2>/dev/null
        rm -rf -- "./${e:?}"
    fi
done < "$names"
verb=removed; [ -n "$dry" ] && verb="would remove"
[ "$n" -gt 0 ] && echo "scratch: $verb $n entries, $((freed / 1024)) MB (unnamed, unchanged since ${since:-yesterday})"
exit 0
