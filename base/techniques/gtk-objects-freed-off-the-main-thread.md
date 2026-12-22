---
type: Technique
title: "GTK objects freed off the main thread: what a thread holds, sys.excepthook, the collector"
tags: [gtk]
sources:
  - { resource: "repo:test/__init__.py" }
  - { resource: "repo:mcomix/run.py" }
  - { resource: "repo:mcomix/page_image.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-13T04:29:26Z" }
---

- **The symptom:** an abort inside GTK on X11, `gdkdisplay-x11.c:2568: gdk_x11_display_error_trap_pop_internal: assertion failed: (trap->end_sequence == 0)`. A window's finalize asks GDK for the default seat, which pushes and pops an X error trap around a round trip; GDK's list of traps has no lock, so two windows freed at once, one on each thread, corrupt it. The analysis and a two-thread C reproduction are in ~/scratch/gtk-prompts/out/current-3-x11-error-trap-abort/. Not a GTK bug: GTK may only be used from the main thread.
- **Whatever a thread holds, it may be the last to let go of.** `threading.Thread(target=self.method)` holds self; so do its args and a closure over self. When the thread ends, Thread.run deletes its target and args on that thread. Hand a thread module functions and `weakref.ref(widget)`, and send results through `GLib.idle_add` to a module function that dereferences the weak reference on the main thread (page_image.py `_decode`/`_show_frame`, library/book_properties.py `_read_comicinfo`, library/book_area.py `_presence_changed`, file_browser.py and file_chooser_base_dialog.py since earlier). A thread that must stop when its widget goes gets `weakref.finalize(widget, stop)`.
- **Safe without that:** a thread whose end is handed to the main loop by a source that holds the object, joined there (dialog.WorkDialog `_ended`); and the WorkerThread pools, whose threads run the pool's own `_run`, the widget held only through a cycle the collector frees.
- **sys.excepthook is captured by every Thread at creation** (`threading._make_invoke_excepthook`). A bound method there makes every thread hold its object: MComixTest's did, and daemon `animation` threads freed whole test cases and their windows. The hook is a module function now (`test/__init__.py` `_callback_raised`, `_CALLBACK_ERRORS`).
- **The cyclic collector runs on whichever thread allocates past the threshold.** The suite turns it off (`gc.disable()` in test/__init__.py) and collects between tests; the program does the same since 95376802 (`run.collect_garbage_on_the_main_thread`, a 1 s main-loop check collecting the oldest generation whose count is past its threshold; counts keep growing with the collector off, on 3.12 and 3.14).
- **The guard:** MComixTest puts a `weakref.finalize` on every test case that records the thread it was freed on; a test during which an earlier case was freed off the main thread fails with "freed off the main thread: <test id> on <thread>". To test one widget: `weakref.finalize(obj, lambda: freed.append(threading.current_thread()))`, drop it, `pump()`, `gc.collect()`, and expect `[threading.main_thread()]` while the thread is still held open (a patched function waiting on an Event). Before the pump the C side may still hold the window, which hides the bug.
- **Auditing:** `git grep -n -A3 "threading.Thread(\|WorkerThread(" mcomix/` lists every thread start; for each, what the target, args and closure reach. 17 files at 55429249.
