"""Starts the test version without a window and looks 4 times a second at what its main thread is doing; prints the long stretches. Only looks at the program it started itself. args: <seconds> [extra game options]"""
import collections, ctypes as C, ctypes.wintypes as W, subprocess, sys, time
G = r'D:\NorthernSkyCity_Game\Windows\NorthernSkyCity\Binaries\Win64'; SY = r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Game Project\NorthernSkyCity\Binaries\Win64'
k = C.WinDLL('kernel32', use_last_error=True); d = C.WinDLL('dbghelp', use_last_error=True); U6 = C.c_uint64; H = C.c_void_p
class TE(C.Structure): _fields_ = [('s', W.DWORD), ('u', W.DWORD), ('tid', W.DWORD), ('pid', W.DWORD), ('b', W.LONG), ('p', W.LONG), ('f', W.DWORD)]
class AD(C.Structure): _fields_ = [('Offset', U6), ('Segment', W.WORD), ('Mode', C.c_int)]
class SF(C.Structure): _fields_ = [('PC', AD), ('Ret', AD), ('Frame', AD), ('Stack', AD), ('BStore', AD), ('FT', H), ('Params', U6 * 4), ('Far', W.BOOL), ('Virtual', W.BOOL), ('Res', U6 * 3), ('Kd', C.c_byte * 256)]
class SI(C.Structure): _fields_ = [('Size', W.ULONG), ('Type', W.ULONG), ('R', U6 * 2), ('Idx', W.ULONG), ('Sz', W.ULONG), ('Mod', U6), ('Fl', W.ULONG), ('Val', U6), ('Addr', U6), ('Reg', W.ULONG), ('Sc', W.ULONG), ('Tag', W.ULONG), ('NL', W.ULONG), ('ML', W.ULONG), ('Name', C.c_char * 600)]
for f, r, a in (('OpenProcess', H, [W.DWORD, W.BOOL, W.DWORD]), ('OpenThread', H, [W.DWORD, W.BOOL, W.DWORD]), ('CreateToolhelp32Snapshot', H, [W.DWORD, W.DWORD]), ('Thread32First', W.BOOL, [H, H]), ('Thread32Next', W.BOOL, [H, H]), ('SuspendThread', W.DWORD, [H]), ('ResumeThread', W.DWORD, [H]), ('GetThreadContext', W.BOOL, [H, H])): g = getattr(k, f); g.restype = r; g.argtypes = a
d.SymInitialize.argtypes = [H, C.c_char_p, W.BOOL]; d.SymFromAddr.argtypes = [H, U6, H, H]; d.StackWalk64.argtypes = [W.DWORD, H, H, H, H, H, H, H, H]; d.SymRefreshModuleList.argtypes = [H]
p = subprocess.Popen(f'"{G}\\NorthernSkyCity.exe" /Game/Mangalore/Maps/Mangalore -RenderOffscreen -ResX=1280 -ResY=800 -ForceRes -unattended ' + ' '.join(sys.argv[2:]), creationflags=subprocess.CREATE_NO_WINDOW); t0 = time.time(); time.sleep(4)
sn = k.CreateToolhelp32Snapshot(4, 0); e = TE(); e.s = C.sizeof(e); ok = k.Thread32First(sn, C.byref(e)); T = []
while ok:
    if e.pid == p.pid: T.append(e.tid)
    ok = k.Thread32Next(sn, C.byref(e))
h = k.OpenProcess(0x0410, False, p.pid); th = k.OpenThread(0x004A, False, T[0]); d.SymSetOptions(0x2 | 0x4 | 0x10); print('symbols', d.SymInitialize(h, SY.encode(), True))
raw = C.create_string_buffer(1232 + 16); ctx = (C.addressof(raw) + 15) & ~15; FA = C.cast(d.SymFunctionTableAccess64, H); MB = C.cast(d.SymGetModuleBase64, H); names = {}
def name(a):
    if a not in names:
        s = SI(); s.Size = 88; s.ML = 500; o = U6(); names[a] = s.Name.decode('latin1')[:130] if d.SymFromAddr(h, a, C.byref(o), C.byref(s)) else hex(a)
    return names[a]
S = []
try:
    while p.poll() is None and time.time() - t0 < float(sys.argv[1]):
        k.SuspendThread(th); R = []
        try:
            C.memset(ctx, 0, 1232); C.cast(ctx + 48, C.POINTER(W.DWORD))[0] = 0x10000B
            if k.GetThreadContext(th, ctx):
                q = lambda o: C.cast(ctx + o, C.POINTER(U6))[0]; f = SF()
                for x, o in ((f.PC, 248), (f.Frame, 160), (f.Stack, 152)): x.Offset = q(o); x.Mode = 3
                while len(R) < 70 and d.StackWalk64(0x8664, h, th, C.byref(f), ctx, None, FA, MB, None) and f.PC.Offset: R.append(f.PC.Offset)
        finally: k.ResumeThread(th)
        S.append((time.time() - t0, R)); time.sleep(.25)
finally: p.poll() is None and p.kill()
N = [(t, [name(a) for a in R]) for t, R in S]; print(len(N), 'looks')
# windows of 2 s: which functions are on the stack in nearly every look
last = None
for w in range(0, int(float(sys.argv[1])), 2):
    X = [r for t, r in N if w <= t < w + 2]
    if len(X) < 3: continue
    c = collections.Counter(n for r in X for n in set(r)); keep = [n for n in max(X, key=len) if c[n] >= .85 * len(X)][:16]
    if keep != last: print(f'\n{w} s:'); [print('   ', n) for n in keep]
    last = keep
