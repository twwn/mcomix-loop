"""Run the suite and sample, every 0.1 s, the RSS of all its processes and the tmpfs /tmp in use."""
import json, os, subprocess, sys, time
memdir = os.environ['MEMDIR']
cmd = [sys.executable, '-m', 'pytest', 'test/', '-q', '-n', os.environ.get("MEMN", "8"), '-p', 'no:cacheprovider', '-p', 'memplugin']
proc = subprocess.Popen(cmd, stdout=open(os.path.join(memdir, 'pytest.txt'), 'w'), stderr=subprocess.STDOUT)
def tree(pid):
    kids = {}
    for d in os.listdir('/proc'):
        if d.isdigit():
            try:
                with open('/proc/%s/stat' % d) as f:
                    ppid = int(f.read().rsplit(')', 1)[1].split()[1])
                kids.setdefault(ppid, []).append(int(d))
            except OSError:
                pass
    out, todo = [], [pid]
    while todo:
        p = todo.pop(); out.append(p); todo.extend(kids.get(p, []))
    return out
def rss(p):
    try:
        with open('/proc/%d/statm' % p) as f:
            return int(f.read().split()[1]) * 4096 / 2**20
    except OSError:
        return 0
samples = open(os.path.join(memdir, 'samples.jsonl'), 'w')
while proc.poll() is None:
    st = os.statvfs('/tmp')
    tmp_used = (st.f_blocks - st.f_bfree) * st.f_frsize / 2**20
    pids = tree(proc.pid)
    per = sorted((round(rss(p)) for p in pids), reverse=True)
    samples.write(json.dumps([time.time(), round(sum(per)), round(tmp_used), per[:4]]) + '\n')
    time.sleep(0.1)
samples.close()
print('exit', proc.returncode)
