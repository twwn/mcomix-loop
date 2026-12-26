---
type: Technique
title: Windows 11 checks of uncommitted work with testvm
tags: [windows, testing]
sources:
  - { resource: "repo:mcomix/process.py" }
generated: { by: mcomix-loop/claude-opus-5-6, at: "2026-12-25T00:35:55Z" }
---

For what neither Wine nor the CI can answer before a push: how Windows' own cmd.exe, CreateProcess or Explorer behaves. The skill `testvm` has the commands; `testvm list` first, a machine name of the loop's own, `testvm down <name>` when done.

- **Two trees side by side**: `git archive HEAD` and the working tree pushed to C:/work/old and C:/work/new, one probe script run against both. The old tree has to show the fault, or the probe proves nothing.
- **pytest over SSH dies with 0xC0000005** where a test opens a display: an SSH session has no desktop. Put the command in a .cmd file that writes its output to a file, start that with `testvm gui`, and pull the file.
- **What cmd.exe does with a batch file's arguments** is only proven there. Prior art for the quoting in process.windows_command_line(): Rust's make_bat_command_line() (https://github.com/rust-lang/rust/blob/1.100.1/library/std/src/sys/args/windows.rs) and https://flatt.tech/research/posts/batbadbut-you-cant-securely-execute-commands-on-windows/. test_process.py's `test_no_name_runs_or_is_replaced_in_a_batch_file` runs a real batch file and passes on Windows 11; under Wine it waits in vain (2026-12-25), since Wine's cmd is another program. Deselect it there.
