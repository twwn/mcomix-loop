---
type: Technique
title: "RAR archives a test builds by hand: names rar would refuse"
tags: [testing]
sources:
  - { resource: "repo:test/test_archives.py" }
  - { resource: "repo:mcomix/archive/rar.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-15T12:40:24Z" }
---

- **Only `unrar` is installed here, no `rar`, and `rar` would not write `../x` anyway.** `test/test_archives.py:_stored_rar(path, members)` writes a RAR 4 archive with stored members in about fifteen lines: the marker, a main block (0x73), per member a file block (0x74, flag 0x8000, method 0x30) followed by the data, and an end block (0x7b). Each block's first two bytes are the low 16 bits of the CRC32 of the rest of the block. Both libunrar 7.3.2 and `unrar` read it.
- **Every name it holds comes back exactly from the library's header**, which is what made `../../escaped.txt` testable: the library writes wherever `RARProcessFileW`'s DestName says, without looking at it. So anything joined to a destination has to be cleaned first (at d32e32d0).
- **A prefix without RAR readers**: the Wine prefix has none, so a test on real RAR behaviour needs the skip `_put_rar_set()` uses (`rar.RarArchive.is_available() or rar_external.RarArchive.is_available()`). Without a reader, the later volumes of a set are not later volumes as far as the library is concerned: it cannot list them, so they read as books that cannot be added.
- **The library overwrites too (probed at 15b71d17)**: a member named `../../victim.conf` replaced an existing file of that name, and `FileHandler._listed_contents` hands the extractor every listed member, pictures or not. The probe is the same hand-built RAR, a file placed where the name points, and `RarArchive.extract()`; run it with the tree under test first on `sys.path`.

- A member name given to the outside programs is a wildcard (at 8b2a57d4): in a RAR holding foo.JPG and *oo.JPG, `unrar p -inul -p- -- a.rar '*oo.JPG'` prints both files run together, and so does `7z x -so -i@list` with *oo.JPG in the list. libunrar 7.3.2 instead reports such a member written and writes nothing. To read one member exactly, take it from the stream of the whole archive by its place in the listing (the handlers' iter_extract()). `rar a -inul out.rar -- foo.JPG '*oo.JPG'` builds the case on Linux; Windows cannot hold the name.

- **rar and unrar 7.30 and names holding a '*' (at 6dd97923, 2026-12-15)**: `rar a -r t.rar foo.JPG '*oo.JPG'` stores only foo.JPG, without -r both, and in a folder holding only '*oo.JPG' `rar a -r` fails with errno=2; so a test builds such a RAR without -r (test_archives.make_archive no longer passes it). The outside unrar 7.30 leaves such a member out of `vt`, `l`, `lb` and `p` altogether, with no message (RARLAB's 7.30 notes, item 15b, "additional output filtering in console RAR"), while libunrar 7.3.3 and 7z list it; test_archives._outside_unrar_hides_star_names() tells the two apart by GlobEntries.rar listing fewer than 4 members. libunrar's handler then gets nothing from unrar and goes on to 7z.
