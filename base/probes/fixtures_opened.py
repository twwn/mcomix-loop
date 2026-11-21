import os, sys
_ROOT = os.path.abspath('test/files')
_seen = set()
_OUT = '/tmp/claude-1000/-tmp-mcomix-git/f4a0d57a-09a0-4bd9-a470-5a8854546708/scratchpad/opened/%d.txt' % os.getpid()
def _hook(event, args):
    if event in ('open', 'os.listdir', 'os.scandir', 'shutil.copyfile', 'os.stat') and args:
        p = args[0]
        if isinstance(p, bytes):
            p = os.fsdecode(p)
        if isinstance(p, str):
            p = os.path.abspath(p)
            if p.startswith(_ROOT) and p not in _seen:
                _seen.add(p)
                with open(_OUT, 'a') as f:
                    f.write(p + '\n')
    elif event == 'subprocess.Popen' and len(args) > 1:
        for a in args[1] or ():
            a = os.fsdecode(a) if isinstance(a, bytes) else str(a)
            if _ROOT in os.path.abspath(a) if not a.startswith('-') else False:
                with open(_OUT, 'a') as f:
                    f.write(os.path.abspath(a) + '\n')
sys.addaudithook(_hook)
