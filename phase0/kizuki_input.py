"""Idle detection with low-level input hooks (Windows only).

Why not GetLastInputInfo: it also counts input that programs inject,
so Kizuki's own navigation keys would look like the user typing.
Low-level hooks see a flag on injected events, so we can ignore them.
"""
import ctypes
import ctypes.wintypes as wt
import threading
import time

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

WH_KEYBOARD_LL = 13
WH_MOUSE_LL = 14
LLKHF_INJECTED = 0x10
LLMHF_INJECTED = 0x01
WM_QUIT = 0x0012

LRESULT = ctypes.c_ssize_t
HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, wt.WPARAM, wt.LPARAM)


class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [("vkCode", wt.DWORD), ("scanCode", wt.DWORD), ("flags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class MSLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [("pt", wt.POINT), ("mouseData", wt.DWORD), ("flags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wt.HINSTANCE, wt.DWORD]
user32.SetWindowsHookExW.restype = wt.HHOOK
user32.CallNextHookEx.argtypes = [wt.HHOOK, ctypes.c_int, wt.WPARAM, wt.LPARAM]
user32.CallNextHookEx.restype = LRESULT
user32.UnhookWindowsHookEx.argtypes = [wt.HHOOK]
user32.GetMessageW.argtypes = [ctypes.POINTER(wt.MSG), wt.HWND, wt.UINT, wt.UINT]
user32.TranslateMessage.argtypes = [ctypes.POINTER(wt.MSG)]
user32.DispatchMessageW.argtypes = [ctypes.POINTER(wt.MSG)]
user32.PostThreadMessageW.argtypes = [wt.DWORD, wt.UINT, wt.WPARAM, wt.LPARAM]
kernel32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
kernel32.GetModuleHandleW.restype = wt.HMODULE


class InputWatcher:
    """Counts real (user) and injected (program) input in a background thread."""

    def __init__(self):
        self.last_real = time.monotonic()
        self.real_count = 0
        self.injected_count = 0
        self._tid = None
        self._ready = threading.Event()
        self._thread = None

    def _on_kb(self, n_code, w_param, l_param):
        if n_code == 0:
            info = ctypes.cast(l_param, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
            self._record(bool(info.flags & LLKHF_INJECTED))
        return user32.CallNextHookEx(None, n_code, w_param, l_param)

    def _on_mouse(self, n_code, w_param, l_param):
        if n_code == 0:
            info = ctypes.cast(l_param, ctypes.POINTER(MSLLHOOKSTRUCT)).contents
            self._record(bool(info.flags & LLMHF_INJECTED))
        return user32.CallNextHookEx(None, n_code, w_param, l_param)

    def _record(self, injected):
        if injected:
            self.injected_count += 1
        else:
            self.real_count += 1
            self.last_real = time.monotonic()

    def _run(self):
        self._tid = kernel32.GetCurrentThreadId()
        # Keep references so the callbacks are not garbage-collected.
        self._kb_proc = HOOKPROC(self._on_kb)
        self._ms_proc = HOOKPROC(self._on_mouse)
        hmod = kernel32.GetModuleHandleW(None)
        hk = user32.SetWindowsHookExW(WH_KEYBOARD_LL, self._kb_proc, hmod, 0)
        hm = user32.SetWindowsHookExW(WH_MOUSE_LL, self._ms_proc, hmod, 0)
        self.hooks_ok = bool(hk) and bool(hm)
        self._ready.set()
        msg = wt.MSG()
        try:
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))
        finally:
            if hk:
                user32.UnhookWindowsHookEx(hk)
            if hm:
                user32.UnhookWindowsHookEx(hm)

    def start(self):
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        self._ready.wait(5)
        return self

    def stop(self):
        if self._tid:
            user32.PostThreadMessageW(self._tid, WM_QUIT, 0, 0)

    def idle_seconds(self):
        return time.monotonic() - self.last_real

    def wait_for_idle(self, seconds=3.0, timeout=60.0):
        """Return True once the user has been idle for `seconds`."""
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if self.idle_seconds() >= seconds:
                return True
            time.sleep(0.1)
        return False
