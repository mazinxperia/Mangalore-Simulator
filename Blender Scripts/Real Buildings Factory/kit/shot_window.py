"""picture of the progress window, opened outside of the screen (only for testing)"""
import subprocess, time, ctypes, os, sys; from ctypes import wintypes; from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); p = subprocess.Popen([sys.executable.replace('python.exe', 'pythonw.exe'), 'Factory v2 window.pyw'], cwd=R, env=dict(os.environ, FW_POS='+6000+100')); time.sleep(7); u, g = ctypes.windll.user32, ctypes.windll.gdi32; ctypes.windll.shcore.SetProcessDpiAwareness(1); H = []
@ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
def cb(h, _):
    b = ctypes.create_unicode_buffer(200); u.GetWindowTextW(h, b, 200); r = wintypes.RECT(); u.GetWindowRect(h, ctypes.byref(r))
    if b.value == 'Mangalore building factory v2' and r.left > 5000: H.append((h, r.right - r.left, r.bottom - r.top))
    return True
u.EnumWindows(cb, 0); h, w, t = H[0]; dc = u.GetWindowDC(h); m = g.CreateCompatibleDC(dc); bm = g.CreateCompatibleBitmap(dc, w, t); g.SelectObject(m, bm); u.PrintWindow(h, m, 2)
class BI(ctypes.Structure): _fields_ = [('s', wintypes.DWORD), ('w', wintypes.LONG), ('h', wintypes.LONG), ('p', wintypes.WORD), ('b', wintypes.WORD), ('c', wintypes.DWORD), ('z', wintypes.DWORD * 5)]
i = BI(40, w, -t, 1, 32, 0); d = ctypes.create_string_buffer(w * t * 4); g.GetDIBits(m, bm, 0, t, d, ctypes.byref(i), 0); Image.frombuffer('RGB', (w, t), d, 'raw', 'BGRX', 0, 1).save(sys.argv[1]); u.PostMessageW(h, 16, 0, 0); time.sleep(1); p.poll() is None and p.terminate(); print(w, t)
