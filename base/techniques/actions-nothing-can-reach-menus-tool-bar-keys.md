---
type: Technique
title: "Actions nothing can reach: menus, tool bar, keys"
tags: [code]
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-13T12:29:37Z" }
---

- The actions are `window.actiongroup._by_name` (ui.ActionGroup); the menus and tool bar are the nested tuples `ui._MENUBAR`, `ui._POPUP` and `ui._TOOLBAR` (a tuple item is (submenu name, children), None a separator); key bindings are the keybinding manager's `_action_to_callback` / `_action_to_bindings`, whose names are a namespace of their own (scroll_*, execute_command_N, ...). A probe on MComixTest building a MainWindow and diffing the three sets ran in 0.55 s; at 26cc181f all 84 actions were reachable (invert_color by CTRL+I only).
- Preferences read into attributes: `grep -rn "self\.\w* = .*prefs\[" mcomix` lists them; each needs a refresh where the preference changes (update_space for the page gap).

## A menu proven unchanged by its model (2026-12-13, 6531b6d9)

A refactor of how a menu is built is proven by dumping its Gio.MenuModel before and after: for each item, `model.iterate_item_attributes(i)` (label, action, target, accel) and `model.iterate_item_links(i)` (section, submenu), recursively. `STATE/probes/test_zz_menudump.py` does it for the library's cover menu (`dialog.book_area._book_menu.get_menu_model()`, on `test_library_dialog._OneBookTest`): copy it under `test/`, run it sealed under Xvfb with `MENUDUMP=<file>` at the new code, copy the HEAD version of the module in, run again to a second file, put the new module back, delete the copy, `cmp`. The cover menu printed 87 lines. Another menu needs only another line to reach its popover.
