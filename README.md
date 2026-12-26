# mcomix-loop

**An unattended maintenance loop for the [MComix GTK 4 fork](https://github.com/twwn/mcomix), packaged as a [Claude Code](https://code.claude.com/docs) skill.**

You start it once, with `/loop /mcomix-loop`.
It wakes every minute; when all that is left waits on a CI run, after up to fifteen.
Each time, it takes lead after lead until the usage window's reserve or the leads run out: a bug, a measured slowdown, an incomplete feature, a refactor with a mechanical proof.
It commits each one, writes itself notes and schedules the next wakeup.
When no lead is left, it looks for more with a sweep: auditors, one line of inquiry each, whose findings it checks before it believes them.

It stops by itself for four reasons only:

- **Quiet** – three iterations in a row committed nothing, advanced no campaign and left no lead from a sweep.
- **Stuck** – a gate broke, and it can neither fix nor attribute the cause.
- **Your data** – something may have touched your real MComix data. It stops at once and names the files and commits.
- **Your call** – a decision that is yours is all that is left. Until then the question waits in its notes, and it works the other leads.

It targets the fork's GTK 4 code base.
Upstream MComix 3 is GTK 3; the loop refuses to run there.

## What it does to your machine

Read this before you install it.
The loop runs unattended.

- **Commits** – to the checkout `claude` was started in, on whatever branch is checked out. Only after the test suite, flake8 and mypy pass.
- **Never** – pushes, stashes, stages a file it did not name, or rewrites history. Its own `loop/*` branches, while nothing of them is pushed, are the exception: it rebases them in their worktrees under `.claude/worktrees/`.
- **Fast-forwards** – the checked-out branch to GitHub's branch of the same name, when it is behind and the tree is clean (`git merge --ff-only`). Committing on a branch behind GitHub would fork the history you pushed. A branch that has diverged stays as it is, and the loop asks.
- **One exception** – the message of its own newest commit, while no remote branch contains it. It uses `git commit --amend --only`, so the tree stays as it is. Any other wrong message gets a `git notes` note.
- **Enforced** – a hook, `scripts/guard.sh`, refuses the forbidden commands. It acts only in the loop's session and, with the settings snippet merged, in that session's subagents. Your other Claude Code sessions in the same checkout are unaffected. If the hook itself fails (missing, crashed, timed out), it refuses every command, and the loop stops.
- **Runs** – the test suite under `xvfb-run`, and probes it writes itself. Each in the foreground, inside `timeout`, and sealed by `scripts/sealed.sh` (below). The hook refuses a Python run that imports MComix, Wine, and a private session bus (`dbus-run-session`) outside Xvfb, so that no dialog reaches your screen.
- **Writes** – to two places only: the checkout, and `state/` in the skill's directory.
- **Posts to GitHub** – only what `config.sh` names. With `ISSUES_REPO`: issues and comments in that repository, and it closes the ones its commits finished. With `ISSUES_PROJECT`: that project's items and fields. What it posts is public, under your account. Unset, it writes nothing to GitHub. A contributor's pull request it finishes on a branch of its own, and leaves pushing to the contributor's branch, commenting and merging to you, with the commands written out.
- **Remembers** – in `state/`, an [Open Knowledge Format](https://github.com/GoogleCloudPlatform/open-knowledge-format) bundle: techniques, your rulings, what it examined and left alone, its notes, probes and gate logs. It records your rulings and never edits them.
- **Keeps out of your MComix data** – `~/.config/mcomix`, `~/.local/share/mcomix`, `~/.cache/mcomix`, the Flatpak's `~/.var/app/io.github.twwn.mcomix` and `recently-used.xbel`, under `XDG_*_HOME` where you set those. A test reaches them from Python, where no hook sees it: one the loop wrote once replaced the author's bookmarks. So everything that runs MComix code goes through `scripts/sealed.sh`, which hides these folders behind empty ones that vanish with the run, using bubblewrap. A folder that does not exist yet is hidden too, and bubblewrap leaves it behind as an empty directory. The hook refuses a run of the code under test without it, and any command, read or edit that names these folders. With the settings snippet merged, Claude Code denies edits there too.
- **Uses `auto` permission mode** – a permission prompt would stall a loop nobody watches. Claude Code's classifier still reviews every command but one: closing an issue in your repository, which the settings snippet allows.
- **May open a git worktree** – at `<checkout>/.claude/worktrees/campaign`, for a change too large for one commit. Only for a campaign you approved.
- **May start subagents** – when no lead can be worked, up to five auditors, each in a worktree of its own under `<checkout>/.claude/worktrees/`. They change nothing in the checkout, commit nothing and post nothing, and the guard holds them to it. Each costs a subagent's tokens: on the author's plan 5 to 7% of the 5-hour window, so a five-lens sweep costs about what an hour of the loop does. A lens that keeps finding nothing is retired and runs less and less often. It needs the guard's hook in your settings. `SWEEP_EVERY=0` in `config.sh` turns sweeps off.
- **Spends your plan's 5-hour and 7-day windows** – the same ones your own sessions use. With the status line from the settings snippet, it knows how much is left. A sweep starts only the auditors that fit. Past the 5-hour reserve, 3% by default, it starts nothing new and waits for the reset. Past the 7-day reserve, 8% by default, it does the same until the week resets, so that you keep some of the week. Without the status line, it works blind and is cut off when the window runs out.
- **May look for features** – only with `SWEEP_FEATURES=1`. One subagent of a sweep is then a scout, which looks for what MComix lacks and reads other programs' manuals and trackers on the web. What it proposes is built only if one of your rulings gives new features to the loop. Otherwise it waits in the notes as a question. Off by default.

If that is more than you want an unattended process to do, do not install it.

## Requirements

- Linux.
- Claude Code 2.1.295 or later, with `/loop` and `ScheduleWakeup`, on a plan that offers `auto` mode. Older versions ignore the guard's `onFailure: block`, so a guard that fails lets the command through.
- In the checkout's environment: `pytest` with `pytest-xdist`, `flake8`, `mypy`, `xvfb-run` (from Xvfb) and the gettext tools.
- `bwrap` (bubblewrap), with unprivileged user namespaces allowed. Without it the gates do not run.
- `jq`, optional. Without it, the hooks read their input with `python3`, which is slower to start.
- Optional: a venv of the dependency floors at `state/scratch/floorsenv` (CPython 3.12 with PyGObject 3.48.2, pycairo 1.25.1 and Pillow 10.2.0, as the CI's floors job installs them). Without it `gates.sh` reports `floors: SKIPPED`, and the technique "A test that passes here and fails in the CI" says how to build it.
- Optional: the tools the techniques name, such as `vulture` and `zizmor`, or `cage`, `wtype` and `grim` for probes under Wayland. Install them on the system. `auto` mode refuses to fetch a tool at run time (`uvx vulture`), so the loop asks for a missing one in its notes.
- A GTK 4 MComix checkout: `mcomix/`, `test/` and `mcomix/constants.py` under a git top level. The hooks, `state.sh` and `gates.sh` check for these.
- `gi.require_version('Gtk', '4.0')` somewhere under `mcomix/`. `state.sh` checks for it.

## Install

As a personal skill, available in every session, with its state outside any repository:

```bash
git clone https://github.com/twwn/mcomix-loop ~/.claude/skills/mcomix-loop
```

Or as a project skill inside the checkout, with `.claude/` in `.git/info/exclude` (step 3):

```bash
git clone https://github.com/twwn/mcomix-loop <checkout>/.claude/skills/mcomix-loop
```

The hooks look in both places.
`git pull` updates the skill.
`state/` is gitignored, so an update leaves it alone.

Then:

1. **Seed the state.** In the skill's directory: `mkdir -p state && cp -r base/. state/`.

   `base/` is another installation's knowledge of this code base:

   - `techniques/` – how to measure and test it. The valuable part.
   - `rejected.md` – what was examined and found fine.
   - `probes/` – the scripts the techniques name.
   - `notes.md` – cut down to the gate numbers and the leads.

   Three parts describe one installation. Adapt them:

   - `config.sh` – set `WORKERS` to what you measure; `-n auto` is slower on this suite. On Python 3.12, or 3.13 before 3.13.6, set `EXPORT_DIR` to a short path. To let the loop file, update and close issues, set `ISSUES_REPO` (`owner/name`) and `ISSUES_PROJECT` (`owner/number`); project items need `gh auth refresh -s project`. If an fsync is slow on the disk that holds `state/` (5 ms on the author's XFS), set `EXPORT_DIR` to a tmpfs: the suite keeps its database files inside the tree, and from an export on such a disk it outgrew `T_PYTEST`. `SWEEP_EVERY` and `SWEEP_WIDTH` set how often sweeps come back and how many auditors run at once; `SWEEP_RETIRE` after how many empty runs in a row a lens is retired (3); `SWEEP_MODEL` and `SWEEP_EFFORT` what they run at (Sonnet, high), which the loop may change for one lens of a sweep, up to Opus, high, and to Fable only when you name it for that run; `SWEEP_CALLS` the tool calls an auditor stops at (40), which the guard enforces; `SWEEP_FEATURES=1` lets a sweep look for what MComix lacks. `WINDOW_RESERVE` is the share of the 5-hour window kept for finishing an iteration (3%); `WEEK_RESERVE` the share of the 7-day window left to your own sessions (8%); `SWEEP_LENS_COST` what one auditor takes of the 5-hour window until the loop has measured it (7%).
   - `project.md` – replace the author's facts with yours: where your fork stands, how you release, which campaigns are finished.
   - `decisions/` – the author's rulings, one file each. Keep those tagged `program` if you build on this fork: they say why the program behaves as it does. Delete those tagged `installation`. Confirm the ones you keep: `python3 scripts/okf.py confirm --as <you> state/decisions/*.md`.

   The loop never edits `config.sh`, `project.md` or a ruling.
   It records new rulings itself, marked unconfirmed until you confirm them.
   Its first iteration measures the gates on your tree and rewrites the notes as its own.

2. **Merge `settings-snippet.json`** into `~/.claude/settings.json`.

   - `defaultMode: auto` – the loop's permission mode.
   - `additionalDirectories` – needed only for the personal install. Write the absolute path if `~` is not expanded.
   - `allow` – `gh issue close` on the repository `ISSUES_REPO` names, so that closing an issue does not wait on the classifier. Replace `twwn/mcomix` with yours, or drop the rule if `ISSUES_REPO` stays unset. The guard still checks the command first.
   - `deny` – MComix's real data.
   - `BASH_DEFAULT_TIMEOUT_MS` – the full gates take longer than the Bash tool's two-minute default.
   - `cleanupPeriodDays` – days before Claude Code deletes transcripts. The default of 30 removes those the loop's commit messages cite as evidence.
   - `attribution.commit` – the commit trailer. Empty, so the loop's commits carry none. Yours to change.
   - `worktree.baseRef: head` – keeps subagent worktrees off `origin/master`.
   - `statusLine` – shows the 5-hour and 7-day windows and the context, and keeps the windows in `state/scratch/usage` for the loop. The windows are your account's, so any session's status line serves. It does nothing if the skill is not installed. To keep a status line of your own, pass its input on: `input=$(cat); printf '%s' "$input" | ~/.claude/skills/mcomix-loop/scripts/statusline.sh --quiet`.
   - `hooks.PreToolUse` – the guard for the loop's subagents. A skill's own hooks do not fire inside a subagent, so without this one they run unguarded, and `state.sh` says so. It runs on every Bash, Monitor, Write, Edit, Read, Grep and Glob call of every session. Outside the loop's subagents it exits at once, after a few milliseconds, and it does nothing if the skill is not installed.

3. **Hide `.claude/` in the checkout:** `echo '.claude/' >> .git/info/exclude`. The campaign worktree and Claude Code's subagent worktrees live there. The loop reads an untracked path in `git status` as someone's work in progress.

4. **Turn off auto memory and shrink the context in the checkout:** `{"autoMemoryEnabled": false, "autoCompactWindow": 300000}` in its `.claude/settings.local.json`.

   Auto memory is a second, uncurated memory, and its index loads into every session.
   Left on, it collects rulings that belong in `decisions/`, and its stale entries contradict the curated files.

   `autoCompactWindow` – iterations share one session, and every request reads its whole context again, which is most of what the loop costs. Without it, a month of requests averaged 366k tokens of context. Replaying them at 300k cost about 46% less by list-price ratios, an upper bound that ignores what is read again after a compaction.
   The guard refuses the loop's writes there anyway; the setting spares the refused attempts.
   It applies to every session in that checkout, interactive ones too.

## Run

```text
cd <checkout> && claude --settings ~/.claude/skills/mcomix-loop/loop-settings.json
/loop /mcomix-loop                 # or: /loop /mcomix-loop do the three leads
```

`loop-settings.json` applies to the loop's session only. It keeps out of every request what the loop never uses: the claude.ai connectors with their tools, the skills synced from claude.ai, and the bundled skills other than `/loop`, which you can still type. On 2.1.337 that was about 44,000 characters per request, some 11,000 tokens. It also keeps the prompt cache for five minutes instead of an hour (`promptCacheTtl`, in effect on 2.1.358), since a write to the hour's cache costs more: of 10,340 pauses between two requests of the loop, 23 lasted between five minutes and an hour. An older Claude Code may not know these keys.

At the first wakeup:

- `/hooks` lists three session hooks, and the subagent hook from your settings.
- The first tool call is `state.sh`. Its first line names your checkout. Its `== usage ==` section names the 5-hour window; "unknown" there means the status line is not set.
- `/permissions` → Recently denied is empty.

- **Cancel** – `Esc` while the loop waits cancels the pending wakeup.
- **Seven days** – Claude Code ends every loop after seven days. Restart it with the same command.
- **The usage windows** – past a reserve, the loop wakes once an hour, or a minute after the reset, and does nothing else until the reset. Such a wakeup prints only the usage, so that waiting does not fill the context. If the window runs out mid-turn anyway, Claude Code continues the turn by itself at the reset unless you press `Esc`.
- **Why it stopped** – in its last report, and in `state/notes.md` under `Questions for the user`.

## How it works

- **`SKILL.md`** – the protocol. Every wakeup appends it to the session again, about 16,000 tokens with the rulings, and every later request reads it until a compaction. So it holds what every iteration needs, an iteration goes on from lead to lead rather than ending after one commit, and what only a sweep needs is in `sweep.md`.
- **`loop-settings.json`** – settings for the loop's session alone, passed with `--settings` (see Run).
- **`scripts/state.sh`** – the first command of every iteration. It prints the checkout and its branch, the tree, the commits since the notes' baseline, the branch against GitHub's, the issues and discussions on GitHub, the notes and the names of the techniques. The notes stay out of it when, with them, the output would pass what Claude Code shows of a command whole (`bashOutputMaxChars`, 30,000 characters by default); it then says to read the file.
- **`scripts/scratch-clean.sh`** – removes from `state/scratch/` what nothing names any more and what has not changed for seven days on which the loop worked. `state.sh` runs it; `--dry-run` lists what would go.
- **`scripts/statusline.sh`** – the status line. Claude Code passes it the plan's usage windows, and it keeps them in `state/scratch/usage`. `state.sh usage` prints them, with what they allow.
- **`sweep.md`, `scripts/sweep.sh`** – the sweep: how the loop runs one, what an auditor is told, and the lenses. Read only when a sweep is due. Each lens's result, its tier and what it took of the 5-hour window go into `state/sweeps.log`; the next sweep plans with the last three measured. For the lenses that look at code as a whole (copies, parallel classes), `sweep.sh` first runs a census over the whole tree and hands the auditor what earlier runs were not given, to account for entry by entry. A lens runs until it finds nothing, then rests until enough commits have come. After three empty runs in a row it is retired: each further rest is longer, and only you bring it back sooner. `sweep.sh tally` shows what each lens has found, run by run. A feature lens rests after every run, and a sweep takes at most one, so that it cannot keep the loop going by itself.
- **`scripts/gates.sh`** – runs the suite; then the test files the change touches twice more, where the CI has failed tests that passed on the author's machine: under the oldest libraries MComix supports, and three times on two processors. The three runs go at once, each on a pair of processors of its own, with the floors run, flake8 and mypy on the processors left. Each run has a hard timeout, inside `xvfb-run` where there is one, so that a killed run leaves nothing in `/tmp`. It prints one line per gate.
- **Kept results** – a gate that passed on the same tree (the same content, untracked files included, the same place, touched test files, interpreters and settings) within `GATE_CACHE_MINUTES` (180) prints its earlier line instead of running again, so a commit of a gated tree, and the next iteration's check of it, cost no second run. `--fresh` runs it anyway. The results are kept in `state/scratch/gates-kept/`.
- **One suite at a time** – every `gates.sh` on the machine takes a lock (`/tmp/mcomix-loop-gates.lock`) for the suite and the runs after it, so the loop and a session of yours take turns instead of slowing each other towards the timeout. A run waits at most `GATE_LOCK_WAIT` (180 s), then runs beside the other. Each wait is printed and logged in `state/scratch/lock-waits.log`.
- **`scripts/sealed.sh`** – runs a command with MComix's real data, configuration and cache folders hidden behind empty tmpfs mounts, and the recent-files list read-only and empty. `gates.sh` runs every pytest through it, and the loop its probes.
- **Exported trees** – `gates.sh --export` measures a clean `git archive`. Exports share one mypy cache, so mypy takes a second there, not half a minute.
- **Worktrees** – `gates.sh --tree` keeps the logs of a tree other than the checkout in `state/scratch/logs/<tree>/`, so gates can be started at once in two worktrees; their suites take turns. Exports cannot: each new one removes the last.
- **A second session** – a second loop session on the same checkout keeps its logs and its stamp for the Stop hook in `state/scratch/logs/session-<id>/`, while the other session's gates ran within `GATE_SESSION_MINUTES` (120).
- **`guard.sh`** – PreToolUse hook. It enforces the never-rules. It notes each commit the loop makes, to know its own later.
- **`subagent-guard.sh`** – PreToolUse hook from your settings. It runs `guard.sh` for the subagents of a loop session, which it knows by the mark `guard.sh` leaves in `state/scratch/sessions/`. In any other session it does nothing.
- **`stop-check.sh`** – Stop hook. It keeps a turn going while the gates ran after the notes were last written, or while the bundle is broken. It counts only its own session's gate runs. It never holds back a session outside a checkout.
- **Compaction hook** – SessionStart, on compaction. It prints `invariants.md`.
- **Hooks are per session** – the three in `SKILL.md` are registered only for the session that invoked the skill.
- **Hands off the skill** – the loop edits nothing in this directory except `state/`. Inside `state/` it never edits `config.sh` or `project.md`. The guard enforces both.

### The memory

`state/` is an [OKF 0.2](https://github.com/GoogleCloudPlatform/open-knowledge-format) bundle.
Every `.md` in it opens with YAML frontmatter naming its `type`.
The `index.md` files are generated.
`scripts/okf.py` lists, renders and checks the bundle.

| In `state/` | Type | Holds | Written | Read |
|---|---|---|---|---|
| `notes.md` | Iteration Notes | Gate numbers, open campaign, questions, the last claim, leads | Rewritten every iteration | In full, every iteration |
| `techniques/*.md` | Technique | How to measure and test this code base. One topic each, with the source files it depends on | Added to, corrected in place with Edit, never deleted | Names every iteration, flagged when a source changed. Files on demand |
| `rejected.md` | Rejection Register | What was examined and left alone, and why | Added to, corrected in place with Edit | By `grep`, before each lead |
| `decisions/*.md` | Ruling | Your rulings, each stated as the rule it sets, tagged `program` or `installation` | By `okf.py ruling`, never edited. Confirmed by you | In the prompt: those on the installation in full, those on the program by title; `okf.py rulings --full <word>` prints one in full. Confirmed ones marked, replaced ones left out |
| `project.md` | Installation | The facts of your installation | By you | In full, in the prompt |

`reference.md` holds the task list and the facts of the code base.
It goes into the prompt with the last two.

A technique names its sources as `repo:<path>`, a file in the MComix checkout.

### Commit messages

The guard notes the parent and subject of each commit the loop makes, in `state/commits.log`, before the commit runs.
That is how the loop tells its own commits from yours.
A commit whose message the guard cannot read in advance is refused.
So is a second commit in the same command, whose parent does not exist yet.

A wrong message on a commit the loop cannot amend becomes a note.
`git log` shows notes; GitHub does not.
To carry notes across your own rebases: `git config notes.rewriteRef refs/notes/commits`.
Or fold them into the messages.

## Publishing your state

The techniques and the probes improve with use.
They are meant to be pushed back.

Run `scripts/publish-base.sh` by hand, with no loop session open.
It copies `state/` into `base/`:

- **Whole** – techniques, probes and `rejected.md`. Also the rulings and `project.md`, as the author's worked example.
- **Trimmed** – `notes.md`. The sections about one installation are blanked, and the lines about its checkout and machine are dropped. The gate numbers are marked as a seed.
- **Never** – `config.sh`, `commits.log`, `sweeps.log` and `scratch/`.

It replaces your home path in what it copies.
It regenerates the index files, adds a `log.md` entry and checks conformance.
Last, it lists lines that look personal: a home path in any spelling, the checkout's path, a GPU name, another session's review process.
Reword or drop them before you commit.

## Adapting it to another project

It is not generic.
The project-specific parts are in known places:

- **Fingerprint and settings** – `scripts/paths.sh`.
- **Gate commands** – `scripts/gates.sh`.
- **The user's data folders** – `scripts/sealed.sh`, and `real_dirs` in `scripts/guard.sh`.
- **The GTK, xdist and data-path rules** – the "Guardrails", "Verification gates" and "Evidence standards" sections of `SKILL.md`.
- **The code base's facts** – `reference.md`.
- **What sweeps look for** – the lenses in `sweep.md`.

The protocol carries over unchanged: state, gates, notes, campaigns, ending, hooks.

## License

[MIT](LICENSE).
