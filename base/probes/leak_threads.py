"""pytest plugin: after each test, name the non-daemon threads alive
that were not alive before it, into $LEAK_OUT (one line per test)."""
import os
import threading
import pytest

_seen = set()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_teardown(item):
    yield
    alive = [t for t in threading.enumerate()
             if not t.daemon and t is not threading.main_thread()]
    new = [t.name for t in alive if id(t) not in _seen]
    _seen.update(id(t) for t in alive)
    if new:
        with open(os.environ['LEAK_OUT'], 'a') as out:
            out.write('%s %s\n' % (item.nodeid, ' '.join(new)))
