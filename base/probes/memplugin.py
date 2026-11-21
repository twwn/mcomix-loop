"""pytest plugin: after each test, this worker's peak and current RSS, in MB."""
import json, os, resource, time

_out = None

def _rss_mb():
    with open('/proc/self/statm') as f:
        return int(f.read().split()[1]) * os.sysconf('SC_PAGE_SIZE') / 2**20

def pytest_runtest_logfinish(nodeid, location):
    global _out
    if _out is None:
        worker = os.environ.get('PYTEST_XDIST_WORKER', 'main')
        _out = open(os.path.join(os.environ['MEMDIR'], 'tests-%s.jsonl' % worker), 'a')
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    _out.write(json.dumps([time.time(), nodeid, round(peak), round(_rss_mb())]) + '\n')
    _out.flush()

if os.environ.get('MEMTRIM'):
    import ctypes, gc
    _libc = ctypes.CDLL('libc.so.6')

    def pytest_runtest_teardown(item, nextitem):
        gc.collect()
        _libc.malloc_trim(0)
