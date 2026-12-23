"""xkey.py DISPLAY key [hold_ms] ...  press keys via XTEST (key names as X keysyms: Return, c, x, Up...)"""
import ctypes, sys, time
X = ctypes.CDLL('libX11.so.6'); T = ctypes.CDLL('libXtst.so.6')
X.XOpenDisplay.restype = ctypes.c_void_p; X.XStringToKeysym.restype = ctypes.c_ulong
X.XKeysymToKeycode.argtypes = [ctypes.c_void_p, ctypes.c_ulong]; X.XFlush.argtypes = [ctypes.c_void_p]
T.XTestFakeKeyEvent.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_int, ctypes.c_ulong]
d = X.XOpenDisplay(sys.argv[1].encode())
args = sys.argv[2:]; i = 0
while i < len(args):
    k = args[i]; i += 1
    if k.startswith('sleep'): time.sleep(float(k[5:])); continue
    k = {'L2key': '1', 'R2key': '3'}.get(k, k); hold = 0.12
    if i < len(args) and args[i].replace('.', '').isdigit(): hold = float(args[i]); i += 1
    kc = X.XKeysymToKeycode(d, X.XStringToKeysym(k.encode()))
    T.XTestFakeKeyEvent(d, kc, 1, 0); X.XFlush(d); time.sleep(hold); T.XTestFakeKeyEvent(d, kc, 0, 0); X.XFlush(d); time.sleep(0.15)
