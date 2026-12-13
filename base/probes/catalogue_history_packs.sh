#!/bin/bash
# Build one throwaway git repo per variant from the history of a few catalogues; print pack sizes.
set -e
REPO=${REPO:-$PWD}   # run from the checkout
W=${1:?work directory, e.g. a new folder under the scratchpad}
rm -rf "${W:?}"; mkdir -p "$W"
LANGS="de ru ja fr el pt_BR"
mapfile -t COMMITS < <(git -C $REPO rev-list --reverse HEAD -- 'mcomix/messages/*/LC_MESSAGES/mcomix.po')
echo "commits: ${#COMMITS[@]}"
for v in mo_committed mo_default mo_nohash po_committed po_noloc po_noloc_nowrap; do git init -q "$W/$v"; done
for c in "${COMMITS[@]}"; do
  for l in $LANGS; do
    p=mcomix/messages/$l/LC_MESSAGES/mcomix
    git -C $REPO show "$c:$p.po" > "$W/in.po" 2>/dev/null || continue
    git -C $REPO show "$c:$p.mo" > "$W/mo_committed/$l.mo" 2>/dev/null || true
    msgfmt "$W/in.po" -o "$W/mo_default/$l.mo" 2>/dev/null || continue
    msgfmt --no-hash "$W/in.po" -o "$W/mo_nohash/$l.mo"
    cp "$W/in.po" "$W/po_committed/$l.po"
    msgcat --no-location "$W/in.po" -o "$W/po_noloc/$l.po"
    msgcat --no-location --no-wrap "$W/in.po" -o "$W/po_noloc_nowrap/$l.po"
  done
  for v in mo_committed mo_default mo_nohash po_committed po_noloc po_noloc_nowrap; do
    git -C "$W/$v" add -A; git -C "$W/$v" -c user.name=x -c user.email=x@x commit -qm "$c" --allow-empty
  done
done
for v in mo_committed mo_default mo_nohash po_committed po_noloc po_noloc_nowrap; do
  git -C "$W/$v" repack -adfq
  pk=$(du -cb "$W/$v"/.git/objects/pack/*.pack | tail -1 | cut -f1)
  git -C "$W/$v" repack -adfq --window=250 --depth=50
  pa=$(du -cb "$W/$v"/.git/objects/pack/*.pack | tail -1 | cut -f1)
  tree=$(du -cb "$W/$v"/*.?o | tail -1 | cut -f1)
  echo "$v tree=$tree pack_default=$pk pack_aggressive=$pa"
done
