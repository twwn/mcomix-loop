import os, signal, subprocess, sys, threading, time
from gi.repository import GLib
how = sys.argv[1]
from mcomix import process
if how == 'handler': signal.signal(signal.SIGCHLD, process.collect_ended)
loop = GLib.MainLoop()
wrong = {'pipes': 0, 'plain': 0}; runs = 0
def work():
    global runs
    end = time.monotonic() + 12
    while time.monotonic() < end:
        runs += 1
        if subprocess.run(['false'], capture_output=True).returncode != 1: wrong['pipes'] += 1
        if subprocess.run(['false']).returncode != 1: wrong['plain'] += 1
    GLib.idle_add(loop.quit)
threading.Thread(target=work).start()
GLib.timeout_add(5, lambda: True)
loop.run()
print(how, 'runs of each', runs, 'read as success', wrong)
