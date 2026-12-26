---
type: Ruling
title: "During the Rust rewrite the loop makes fixes only, on reports"
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-12-22T03:21:47Z" }
replaces: [2026-10-30-the-loop-may-add-features-and-improve-existing, 2026-10-17-menus-dialogs-and-defaults-are-the-loop-s-to, 2026-12-18-optimising-and-refactoring-is-a-standing-order, 2026-11-21-an-iteration-goes-on-while-work-worth-doing]
verified:
  - { by: "human:twwn", at: "2026-12-22T03:22:47Z" }
---

While MComix is rewritten in Rust, the Python program is kept releasable and otherwise left as it is. The loop changes code under mcomix/ only to fix a bug that the user, a GitHub issue or a discussion reports, to answer a security report, to repair a red CI run, or to follow a dependency or runner change that breaks the build, the tests or a package. It adds no feature, improves no existing one, makes no optimisation or refactor look, changes no menu, dialog or preference default, and starts no sweep unless the user orders that sweep. A fix changes only what the report needs. A fix that changes what a user sees or what MComix writes to disk says so in its commit body, in a line beginning 'Behavior:', so that the rewrite can mirror it. Leads in the notes that are not such fixes stay there unworked. When no such work is left, the iteration ends, and three quiet iterations stop the loop; the user starts it again when a report comes. This holds until the user says the rewrite is over.
