import os, sys
ROOT = os.environ['TRAP_ROOT']; LOG = os.path.join(os.environ['TRAP_LOG'], 'p%d' % os.getpid())
EVENTS = {'open','os.mkdir','os.rename','os.remove','os.rmdir','os.utime','os.chmod','os.listdir','os.scandir','sqlite3.connect','os.truncate','shutil.rmtree'}
busy = False
def hook(event, args):
    global busy
    if busy or event not in EVENTS: return
    hit = [a for a in args if isinstance(a, (str, bytes)) and os.fsdecode(a).startswith(ROOT)]
    if not hit: return
    busy = True
    try:
        mode = args[1] if event == 'open' and len(args) > 1 else ''
        flags = args[2] if event == 'open' and len(args) > 2 else 0
        kind = 'WRITE' if event not in ('open','os.listdir','os.scandir') or (isinstance(flags, int) and flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT)) else 'read'
        with open(LOG, 'a') as f:
            f.write('%s %s %s %s\n' % (kind, event, os.path.relpath(os.fsdecode(hit[0]), ROOT), os.environ.get('PYTEST_CURRENT_TEST','-')))
    finally: busy = False
sys.addaudithook(hook)
