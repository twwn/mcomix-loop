---
type: Ruling
title: "CI: pip installs come from hashed lock files, which Dependabot updates weekly"
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-12-23T15:07:07Z" }
---

Every pip install in .github/workflows/ installs from a lock file with --require-hashes, and MComix itself with --no-deps --no-build-isolation -e . The locks are .github/requirements/*.txt and .github/floors/floors.txt, each written by uv pip compile from the .in file beside it. Dependabot updates .github/requirements/ every week, in one pull request the suite runs on, which is how a new release meets the suite; the ecosystem is uv, since pip's drops the locks' markers. The floors are not Dependabot's to raise. When a lock is written by hand, it takes the newest versions, checked online. Dependabot's pull requests are merged by the user, not automatically.
