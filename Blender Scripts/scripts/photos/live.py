"""Runs in the open Blender window: looks twice a second for a new step (a .py file in the folder given after --), does it, writes the answer beside it. So the work can be watched. Local files only."""
import bpy, sys, os, traceback, io, contextlib, time
W = sys.argv[sys.argv.index('--') + 1].replace('\\', '/'); G = dict(bpy=bpy, ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/'), __name__='live')
def look():
    for f in sorted(os.listdir(W + '/in')):
        if not f.endswith('.py'): continue
        p = W + '/in/' + f; src = open(p, encoding='utf-8').read(); os.remove(p); b = io.StringIO(); t = time.time()
        try:
            with contextlib.redirect_stdout(b): exec(compile(src, f, 'exec'), G)
        except BaseException: b.write('\nFAILED ' + traceback.format_exc()[-1800:])
        open(W + '/out/' + f + '.t', 'w', encoding='utf-8').write(b.getvalue() + f'\n[{time.time() - t:.1f} s]'); os.replace(W + '/out/' + f + '.t', W + '/out/' + f + '.txt'); break
    return .5
bpy.app.timers.register(look, first_interval=1., persistent=True); print('LIVE', W, flush=True)
