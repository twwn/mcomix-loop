---
type: Technique
title: "pyright LSP: navigation, and a second type checker beside mypy"
tags: [code]
sources:
  - { resource: "repo:pyproject.toml" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-13T00:30:00Z" }
---

# pyright LSP: navigation, and a second type checker beside mypy

The Claude Code plugin pyright-lsp (installed 2026-12-13) gives the `LSP` tool (deferred: `ToolSearch select:LSP`) over `/usr/bin/pyright-langserver` (pyright 1.1.414). There is no pyrightconfig.json; it runs with defaults over the checkout.

## Navigation

- `incomingCalls`, `findReferences`, `hover`, `goToDefinition`, `documentSymbol` take a 1-based line and character on the name. They answer the "who calls X / where is Y used" questions a refactor needs without grepping, and see through `module.func` and method calls on typed receivers, which a grep for the bare name over-matches (a method name shared by several classes) or misses (a name built at run time).
- **Trap: the first `findReferences` of a session returned only the declaration** (webp_books.skip_if_open, 1 reference); the same call a minute later, once the workspace was indexed, returned all 6 across 4 files. A first answer that finds nothing but the declaration is asked again before it is believed, and a removal ("no caller left") is confirmed by `git grep -n` as well.
- What reaches a name dynamically (GTK signal names as strings, `getattr`, actions by name, `test_*` discovery) is invisible to it as to any static tool.

## Diagnostics

- After each Edit the harness shows pyright's new diagnostics on the edited file. mypy (strict, no explicit Any) stays the gate; pyright's report is a second opinion, not a gate.
- Noise to ignore: `reportMissingModuleSource` on every `gi.repository` import (the stubs have no source; 252 at d557f2ac); most `reportAttributeAccessIssue` (115) are PyGObject stub gaps; `reportArgumentType` on `GLib.idle_add(_hand_over, ref, method, args...)` is pyright not matching a ParamSpec through `*user_data`, which mypy accepts.
- Worth reading: `reportPossiblyUnboundVariable` (13 at d557f2ac), `reportCallIssue`, `reportReturnType`, `reportOptionalCall`, `reportRedeclaration`, `reportIncompatible*Override`, and the hints "X is not accessed" (a dead local or parameter).
- The whole tree: `timeout -k 5 170 pyright mcomix --outputjson > STATE/scratch/pyright.json` (6 s, imports nothing, so no seal or Xvfb is needed); count by rule with a few lines of Python over `generalDiagnostics`. Keep the file as the baseline, so that the next run triages only what is new.
