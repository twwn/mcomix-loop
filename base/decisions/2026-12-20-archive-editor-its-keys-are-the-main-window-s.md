---
type: Ruling
title: "Archive editor: its keys are the main window's keys for the same commands"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T19:53:09Z" }
---

The archive editor answers the main window's keybindings for the commands it shares with the window, whatever keys the preferences give them: Rename page (F2) renames the selected page or comment file, Delete (Delete, KP_Delete) removes what is selected in the list with the focus, Copy page (Ctrl+C) copies the selected pages as files, Save page as (Ctrl+Shift+S) saves the selected page, and Undo, Redo and Undo all act on the editor's changes. The editor has no keys of its own for these. Keys for which the window has no command stay fixed: Ctrl+V pastes, Ctrl+A selects every page, Ctrl with the arrows and Ctrl+Space are GTK's grid keys, Alt with the arrows, Home and End moves pages, Enter shows the focused page, Menu and Shift+F10 open the list's menu, and Escape closes the editor. The editor's menus are built as they open and show the keys the commands have then, and the Undo button's tooltip names the Undo key. docs/shortcuts.md lists both sets under The archive editor.
