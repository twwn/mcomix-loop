"""quoted_labels.py: msgids that quote another msgid ("X"), and the
catalogues whose translation does not hold X's own translation.  Run from
the checkout; reads the catalogues with polib, writes nothing."""
import collections
import glob
import re

import polib


def bare(text):
    text = re.sub(r'\(_?\w\)', '', text)
    return text.replace('_', '').rstrip(' .:…。：')


out = collections.defaultdict(list)
for path in sorted(glob.glob('mcomix/messages/*/LC_MESSAGES/mcomix.po')):
    lang = path.split('/')[2]
    live = [e for e in polib.pofile(path) if not e.obsolete]
    labels = collections.defaultdict(set)
    for e in live:
        labels[bare(e.msgid).lower()].add(bare(e.msgstr))
    for e in live:
        for quoted in re.findall(r'"([^"]+)"', e.msgid):
            says = labels.get(bare(quoted).lower())
            plain = e.msgstr.replace('_', '')
            if says and not any(s.lower() in plain.lower() for s in says):
                out[quoted, e.msgid].append((lang, sorted(says), plain))
for (quoted, msgid), rows in out.items():
    print('##', repr(quoted), 'in', repr(msgid[:110]))
    for lang, says, text in rows:
        i = [m.group(0) for m in re.finditer(
            r'[«„“"”‘「»][^«„“"”‘「»’]*[»“”"’」«]', text)]
        print('  ', lang, says, '|', i or text[:160])
