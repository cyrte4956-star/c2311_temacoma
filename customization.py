import ctypes
import datetime as dt
import json
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
import traceback
import urllib.request
from pathlib import Path
from tkinter import colorchooser, ttk
from tkinter import font as tkfont

import pystray
from PIL import Image, ImageDraw

BASE_DIR = Path(__file__).parent
CONFIG_PATH = BASE_DIR / "config.json"
CLICKS_PATH = BASE_DIR / "clicks.json"
NOTES_PATH = BASE_DIR / "notes.txt"
LOG_PATH = BASE_DIR / "wincustom.log"

KEY = "#010101"
BG, CARD, CARD2, HOVER = "#0c0b0d", "#161316", "#21191d", "#2e1f26"
ACC, SEL, CRIMSON = "#e11d48", "#881337", "#ff2e55"
ACH_DONE_BG, ACH_DONE_FG = "#132a1c", "#22c55e"
TXT, MUTED = "#ffffff", "#a3969c"

CHERNIHIV_COORDS = [51.4982, 31.2893]
DAYS = ["понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье"]
MONTHS_SHORT = ["янв", "фев", "мар", "апр", "мая", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"]
STEM = set("бвгеёийкмнпрьыю" "bdefhklmnpr")

FIXED_STYLE_NAME = "футуризм"
FIXED_FONT_NAME = "как в стиле"
STYLES = {
    FIXED_STYLE_NAME: dict(font="Tenor Sans", day_font="Tenor Sans", align="center", title=True)
}
FONT_DIR = BASE_DIR / "fonts"
NO_CYRILLIC = {"Poppins ExtraLight", "Poppins Light", "Barlow ExtraLight", "Titillium Web ExtraLight"}
MILESTONES = sorted(set(
    list(range(500, 1_001, 500))
    + list(range(1_000, 100_001, 5_000))
    + list(range(100_000, 1_000_001, 100_000))
    + list(range(1_000_000, 10_000_001, 1_000_000))
))
DEFAULT_HOURS = {"клавиатура": 5.0, "мышь": 4.0, "наушники": 3.0}

DEFAULT_CLOCK = {
    "x": 80, "y": 80, "size": 54, "color": "#ffffff", "accent": ACC,
    "style": FIXED_STYLE_NAME, "font": FIXED_FONT_NAME,
    "offset": 0, "seconds": False, "h24": True, "year": False,
}

DEFAULT = {
    "charge_speedup": 5,
    "battery_visible": True,
    "clicks": 0,
    "unlocked": [],
    "key_sound": "механика",
    "weather_coords": list(CHERNIHIV_COORDS),
    "clocks": [dict(DEFAULT_CLOCK)],
    "devices": [
        {"name": "клавиатура", "icon": "⌨", "hours": 5.0, "wired": True, "level": 100.0},
        {"name": "мышь", "icon": "🖱", "hours": 4.0, "wired": True, "level": 100.0},
        {"name": "наушники", "icon": "🎧", "hours": 3.0, "wired": True, "level": 100.0},
    ],
}

user32 = None
if sys.platform == "win32":
    from ctypes import wintypes
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    user32 = ctypes.windll.user32
    VP = ctypes.c_void_p
    LRESULT = ctypes.c_ssize_t
    HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)

    user32.GetAncestor.restype = VP
    user32.GetAncestor.argtypes = [VP, ctypes.c_uint]
    user32.FindWindowW.restype = VP
    user32.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
    user32.ShowWindow.restype = VP
    user32.ShowWindow.argtypes = [VP, ctypes.c_int]
    user32.GetWindowRect.restype = VP
    user32.GetWindowRect.argtypes = [VP, ctypes.POINTER(wintypes.RECT)]
    user32.SetWindowPos.restype = VP
    user32.SetWindowPos.argtypes = [VP, VP, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
    user32.GetWindowLongW.restype = ctypes.c_long
    user32.GetWindowLongW.argtypes = [VP, ctypes.c_int]
    user32.SetWindowLongW.restype = ctypes.c_long
    user32.SetWindowLongW.argtypes = [VP, ctypes.c_int, ctypes.c_long]
    user32.SetWindowsHookExW.restype = VP
    user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, VP, wintypes.DWORD]
    user32.UnhookWindowsHookEx.restype = VP
    user32.CallNextHookEx.restype = LRESULT
    user32.CallNextHookEx.argtypes = [VP, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]
    user32.GetMessageW.restype = VP
    user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), VP, ctypes.c_uint, ctypes.c_uint]
    user32.PostThreadMessageW.restype = VP
    user32.PostThreadMessageW.argtypes = [wintypes.DWORD, ctypes.c_uint, wintypes.WPARAM, wintypes.LPARAM]


def log_err(msg):
    try:
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(f"[{dt.datetime.now().isoformat()}] {msg}\n")
    except Exception:
        pass


def root_hwnd(win):
    return user32.GetAncestor(win.winfo_id(), 2)


def register_fonts():
    if not user32:
        return
    try:
        gdi = ctypes.windll.gdi32
        gdi.AddFontResourceExW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_void_p]
        for f in list(FONT_DIR.glob("*.ttf")) + list(FONT_DIR.glob("*.otf")):
            gdi.AddFontResourceExW(str(f), 0x10, None)
    except Exception:
        pass


register_fonts()


def hide_from_taskbar(win):
    if not user32:
        return
    try:
        win.update_idletasks()
        h = root_hwnd(win)
        ex = user32.GetWindowLongW(h, -20)
        user32.SetWindowLongW(h, -20, (ex | 0x80) & ~0x40000)
    except Exception:
        pass


def dark_titlebar(win):
    if not user32:
        return
    try:
        win.update_idletasks()
        h, one = ctypes.c_void_p(root_hwnd(win)), ctypes.c_int(1)
        for attr in (20, 19):
            ctypes.windll.dwmapi.DwmSetWindowAttribute(h, attr, ctypes.byref(one), 4)
    except Exception:
        pass


def taskbar_screen_rect():
    if user32:
        tray = user32.FindWindowW("Shell_TrayWnd", None)
        if tray:
            r = wintypes.RECT()
            user32.GetWindowRect(tray, ctypes.byref(r))
            return r.left, r.top, r.right, r.bottom
    sw = ctypes.windll.user32.GetSystemMetrics(0)
    sh = ctypes.windll.user32.GetSystemMetrics(1)
    return 0, sh - 48, sw, sh


def keep_topmost(win):
    if not user32:
        return
    try:
        h = root_hwnd(win)
        user32.SetWindowPos(h, -1, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
    except Exception:
        pass


def get_gpu_load():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
            stderr=subprocess.DEVNULL,
            creationflags=0x08000000 if sys.platform == "win32" else 0,
            timeout=1.0,
        )
        return float(out.decode("utf-8").strip().splitlines()[0])
    except Exception:
        return 0.0


def load_clicks_store(fallback_clicks, fallback_unlocked):
    clicks = int(fallback_clicks or 0)
    unlocked = list(fallback_unlocked or [])
    if CLICKS_PATH.exists():
        try:
            data = json.loads(CLICKS_PATH.read_text(encoding="utf-8"))
            clicks = max(clicks, int(data.get("clicks", clicks)))
            merged = list(dict.fromkeys(unlocked + list(data.get("unlocked", []))))
            unlocked = merged
        except Exception:
            pass
    return clicks, unlocked


def save_clicks_store(clicks, unlocked):
    payload = {
        "clicks": int(clicks),
        "unlocked": list(dict.fromkeys(unlocked)),
        "updated_at": dt.datetime.now().isoformat(timespec="seconds"),
    }
    tmp = CLICKS_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, CLICKS_PATH)


def load_config():
    cfg = json.loads(json.dumps(DEFAULT))
    if CONFIG_PATH.exists():
        try:
            loaded = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            cfg.update({k: v for k, v in loaded.items() if k != "seconds_per_percent"})
        except Exception:
            pass

    normalized_clocks = []
    for c in (cfg.get("clocks") or [dict(DEFAULT_CLOCK)]):
        merged = {**DEFAULT_CLOCK, **{k: v for k, v in c.items() if k in DEFAULT_CLOCK}}
        merged["style"] = FIXED_STYLE_NAME
        merged["font"] = FIXED_FONT_NAME
        merged["size"] = max(24, min(120, int(merged.get("size", 54))))
        merged["x"] = int(merged.get("x", 80))
        merged["y"] = int(merged.get("y", 80))
        if merged["x"] < -2000 or merged["x"] > 6000:
            merged["x"] = 80
        if merged["y"] < -2000 or merged["y"] > 4000:
            merged["y"] = 80
        normalized_clocks.append(merged)
    cfg["clocks"] = normalized_clocks

    normalized_devices = []
    for i, d in enumerate(cfg.get("devices") or DEFAULT["devices"]):
        fallback = DEFAULT["devices"][i % len(DEFAULT["devices"])]
        name = str(d.get("name", fallback["name"])).lower()
        hours = float(d.get("hours", DEFAULT_HOURS.get(name, fallback["hours"])))
        normalized_devices.append({
            "name": name,
            "icon": d.get("icon", fallback["icon"]),
            "hours": hours if hours > 0 else 4.0,
            "wired": bool(d.get("wired", True)),
            "level": float(d.get("level", 100.0)),
            "charging": bool(d.get("charging", False)),
        })
    cfg["devices"] = normalized_devices
    clicks, unlocked = load_clicks_store(cfg.get("clicks", 0), cfg.get("unlocked", []))
    cfg["clicks"] = clicks
    cfg["unlocked"] = unlocked
    cfg["weather_coords"] = list(CHERNIHIV_COORDS)
    return cfg


def rrect(cv, x1, y1, x2, y2, r, **kw):
    pts = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
        x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1
    ]
    return cv.create_polygon(pts, smooth=True, **kw)


def weather_icon(code):
    if code == 0:
        return "☀"
    if code in (1, 2):
        return "⛅"
    if code == 3:
        return "☁"
    if code in (51, 53, 55, 61, 63, 65, 80, 81, 82):
        return "🌧"
    if code in (71, 73, 75, 85, 86):
        return "❄"
    if code in (95, 96, 99):
        return "⛈"
    return "☁"


def fetch_hourly_weather(lat, lon):
    now = dt.datetime.now()
    today_prefix = now.strftime("%Y-%m-%dT")
    fallback = [
        (f"{h:02d}.00", "☀" if 7 <= h <= 18 else "☁", -2 + (h % 5))
        for h in range(24)
    ]
    try:
        url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            "&hourly=temperature_2m,weather_code&forecast_days=1&timezone=Europe%2FKyiv"
        )
        with urllib.request.urlopen(url, timeout=2.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        times = data["hourly"]["time"]
        temps = data["hourly"]["temperature_2m"]
        codes = data["hourly"]["weather_code"]
        by_hour = {}
        for t, temp, code in zip(times, temps, codes):
            if t.startswith(today_prefix):
                hh = int(t.split("T")[1][:2])
                by_hour[hh] = (f"{hh:02d}.00", weather_icon(code), round(temp))
        if len(by_hour) == 24:
            return [by_hour[h] for h in range(24)]
        return fallback
    except Exception:
        return fallback


class Card(tk.Frame):
    def __init__(self, parent, title=None):
        super().__init__(parent, bg=BG)
        self.cv = tk.Canvas(self, bg=BG, highlightthickness=0)
        self.cv.place(x=0, y=0, relwidth=1, relheight=1)
        self.body = tk.Frame(self, bg=CARD)
        self.body.pack(fill="both", expand=True, padx=14, pady=12)
        self.bind("<Configure>", self._draw)
        if title:
            tk.Label(self.body, text=title, bg=CARD, fg=CRIMSON,
                     font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 8))

    def _draw(self, e):
        self.cv.delete("all")
        rrect(self.cv, 0, 0, e.width, e.height, 18, fill=CARD, outline="#381822")


class Pill(tk.Canvas):
    def __init__(self, parent, text, command, bg=CARD, fill=CARD2, fg=TXT, hover=HOVER, pad=28):
        f = tkfont.Font(family="Segoe UI", size=10)
        w, h = f.measure(text) + pad, 34
        super().__init__(parent, width=w, height=h, bg=bg, highlightthickness=0, cursor="hand2")
        self.base, self.hover = fill, hover
        self.shape = rrect(self, 1, 1, w - 1, h - 1, 17, fill=fill, outline="#5a1929")
        self.create_text(w / 2, h / 2, text=text, fill=fg, font=("Segoe UI", 10))
        self.bind("<Enter>", lambda e: self.itemconfig(self.shape, fill=self.hover))
        self.bind("<Leave>", lambda e: self.itemconfig(self.shape, fill=self.base))
        self.bind("<Button-1>", lambda e: command())


class Switch(tk.Canvas):
    def __init__(self, parent, var, command=None, bg=CARD):
        super().__init__(parent, width=42, height=22, bg=bg, highlightthickness=0, cursor="hand2")
        self.var, self.command = var, command
        var.trace_add("write", lambda *a: self.draw())
        self.bind("<Button-1>", self.toggle)
        self.draw()

    def toggle(self, _):
        self.var.set(not self.var.get())
        if self.command:
            self.command()

    def draw(self):
        on = self.var.get()
        self.delete("all")
        rrect(self, 1, 1, 41, 21, 10, fill=ACC if on else "#2b2428", outline="#5a1929")
        x = 22 if on else 3
        self.create_oval(x, 3, x + 16, 19, fill="white", outline="")


def switch_row(parent, text, var, command=None):
    f = tk.Frame(parent, bg=CARD)
    f.pack(fill="x", pady=3)
    tk.Label(f, text=text, bg=CARD, fg=TXT, font=("Segoe UI", 10)).pack(side="left")
    Switch(f, var, command).pack(side="right")


class RingGauge(tk.Canvas):
    def __init__(self, parent, label, size=90):
        super().__init__(parent, width=size, height=size, bg=CARD, highlightthickness=0)
        self.label = label
        self.size = size
        self.set_value(0)

    def set_value(self, pct, center_text=None):
        pct = max(0.0, min(100.0, float(pct)))
        s = self.size
        pad = 7
        self.delete("all")
        self.create_oval(pad, pad, s - pad, s - pad, outline="#2e1920", width=7)
        extent = -(pct / 100.0) * 359.9
        self.create_arc(pad, pad, s - pad, s - pad, start=90, extent=extent, style="arc", outline=CRIMSON, width=7)
        txt = center_text if center_text is not None else f"{pct:.0f}%"
        self.create_text(s / 2, s / 2 - 7, text=txt, fill=TXT, font=("Segoe UI", 12, "bold"))
        self.create_text(s / 2, s / 2 + 13, text=self.label, fill=MUTED, font=("Segoe UI", 8))


class GlobalInputHook:
    WH_KEYBOARD_LL = 13
    WH_MOUSE_LL = 14
    WM_KEYDOWN = 0x0100
    WM_SYSKEYDOWN = 0x0104
    WM_LBUTTONDOWN = 0x0201
    WM_RBUTTONDOWN = 0x0204
    WM_QUIT = 0x0012

    def __init__(self, callback):
        self.callback = callback
        self._thread = None
        self._tid = None
        self._hooks = []
        self._proc_refs = []

    def start(self):
        if not user32 or self._thread:
            return
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self):
        self._tid = ctypes.windll.kernel32.GetCurrentThreadId()

        def k_proc(code, wparam, lparam):
            if code >= 0 and wparam in (self.WM_KEYDOWN, self.WM_SYSKEYDOWN):
                self.callback()
            return user32.CallNextHookEx(self._hooks[0] if self._hooks else 0, code, wparam, lparam)

        def m_proc(code, wparam, lparam):
            if code >= 0 and wparam in (self.WM_LBUTTONDOWN, self.WM_RBUTTONDOWN):
                self.callback()
            return user32.CallNextHookEx(self._hooks[1] if len(self._hooks) > 1 else 0, code, wparam, lparam)

        kp = HOOKPROC(k_proc)
        mp = HOOKPROC(m_proc)
        self._proc_refs = [kp, mp]

        kh = user32.SetWindowsHookExW(self.WH_KEYBOARD_LL, kp, 0, 0)
        mh = user32.SetWindowsHookExW(self.WH_MOUSE_LL, mp, 0, 0)
        self._hooks = [h for h in (kh, mh) if h]

        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), 0, 0, 0) > 0:
            pass

        for h in self._hooks:
            user32.UnhookWindowsHookEx(h)
        self._hooks.clear()

    def stop(self):
        if user32 and self._tid:
            try:
                user32.PostThreadMessageW(self._tid, self.WM_QUIT, 0, 0)
            except Exception:
                pass


class Clock:
    def __init__(self, app, cfg):
        self.app, self.cfg = app, cfg
        w = self.win = tk.Toplevel(app.root)
        w.overrideredirect(True)
        w.configure(bg=KEY)
        try:
            w.attributes("-transparentcolor", KEY)
        except Exception:
            pass
        self._fonts, self._last = None, None
        self.cv = tk.Canvas(w, bg=KEY, highlightthickness=0)
        self.cv.pack()
        hide_from_taskbar(w)
        self.apply()
        w.update_idletasks()
        w.deiconify()

        menu = tk.Menu(w, tearoff=0)
        menu.add_command(label="настройки", command=lambda: app.settings.show())
        self.cv.bind("<Button-1>", self.start_drag)
        self.cv.bind("<B1-Motion>", self.drag)
        self.cv.bind("<ButtonRelease-1>", self.stop_drag)
        self.cv.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))

    def parts(self):
        c = self.cfg
        now = dt.datetime.now() + dt.timedelta(minutes=c["offset"])
        day = DAYS[now.weekday()]
        short = f"{now.day} {MONTHS_SHORT[now.month - 1]}" + (f" {now.year}" if c["year"] else "")
        date = "\u2009".join(short)
        tm = now.strftime(("%H:%M" if c["h24"] else "%I:%M") + (":%S" if c["seconds"] else ""))
        if not c["h24"]:
            tm = tm.lstrip("0") + now.strftime(" %p").lower()
        tm = "–" + "\u200a".join(tm) + "–"
        return day, date, tm

    def apply(self):
        self._last = None
        self.tick()
        self.place()

    def tick(self):
        c = self.cfg
        parts = self.parts()
        key = (parts, c["size"], c["color"], c["accent"], c["seconds"], c["h24"])
        if key != self._last:
            self._last = key
            self.render(*parts)

    def render(self, day, date, tm):
        c, st = self.cfg, STYLES[FIXED_STYLE_NAME]
        size = int(c["size"])
        fams = set(tkfont.families(root=self.app.root))
        fam = st["font"] if st["font"] in fams else "Segoe UI"
        label_fam = self.app.label_font if fam in NO_CYRILLIC else fam

        f_day = tkfont.Font(family=label_fam, size=max(14, round(size * 0.62)))
        f_date = tkfont.Font(family=label_fam, size=max(9, round(size * 0.20)))
        f_time = tkfont.Font(family=label_fam, size=max(9, round(size * 0.20)))
        self._fonts = (f_time, f_day, f_date)

        rows = [(day, f_day, c["color"]), (date, f_date, c["color"]), (tm, f_time, c["accent"])]
        widths = [f.measure(t) for t, f, _ in rows]
        track = max(4, round(f_day.measure("0") * 0.55))
        widths[0] = sum(f_day.measure(ch) for ch in day) + track * (len(day) - 1)
        heights = [f.metrics("linespace") for _, f, _ in rows]
        pad, gap = 4, max(4, size // 10)
        W = max(widths) + 2 * pad
        H = sum(heights) + 2 * gap + 2 * pad

        cv = self.cv
        cv.delete("all")
        cv.configure(width=W, height=H)
        y = pad
        for i, ((text, font, color), h) in enumerate(zip(rows, heights)):
            if i == 0:
                self.draw_cut_text(text, font, color, W, y, h, track, pad, size)
            else:
                cv.create_text(W / 2, y, text=text, font=font, fill=color, anchor="n")
            y += h + gap

    def draw_cut_text(self, text, font, color, W, y, h, track, pad, size):
        total = sum(font.measure(ch) for ch in text) + track * (len(text) - 1)
        x = (W - total) / 2
        cut = max(2, round(size * 0.035))
        for ch in text:
            w = font.measure(ch)
            self.cv.create_text(x, y, text=ch, font=font, fill=color, anchor="nw")
            if ch.isalpha():
                cx = x + w * (0.22 if ch.lower() in STEM else 0.5)
                self.cv.create_rectangle(cx - cut / 2, y, cx + cut / 2, y + h, fill=KEY, outline="")
            x += w + track

    def place(self):
        x, y = int(self.cfg["x"]), int(self.cfg["y"])
        self.win.geometry(f"+{x}+{y}")

    def set_edit_mode(self, enabled):
        if enabled:
            keep_topmost(self.win)
        self.place()

    def start_drag(self, e):
        self._dx, self._dy = e.x_root - self.cfg["x"], e.y_root - self.cfg["y"]

    def drag(self, e):
        self.cfg["x"], self.cfg["y"] = e.x_root - self._dx, e.y_root - self._dy
        self.place()

    def stop_drag(self, _):
        self.app.save()

    def destroy(self):
        self.win.destroy()


class ClickStrip:
    W, H = 140, 28

    def __init__(self, app):
        self.app = app
        w = self.win = tk.Toplevel(app.root)
        w.overrideredirect(True)
        w.configure(bg=KEY)
        try:
            w.attributes("-transparentcolor", KEY)
        except Exception:
            pass
        w.attributes("-topmost", True)
        self.cv = tk.Canvas(w, width=self.W, height=self.H, bg=KEY, highlightthickness=0)
        self.cv.pack()
        hide_from_taskbar(w)
        self.place()

    def place(self):
        left, top, _, bottom = taskbar_screen_rect()
        h = max(24, bottom - top)
        y = top + max(0, (h - self.H) // 2)
        x = left + 16
        self.win.geometry(f"+{x}+{y}")
        keep_topmost(self.win)

    def draw(self):
        self.cv.delete("all")
        self.cv.create_text(8, self.H // 2, anchor="w", fill="#ffffff",
                            font=("Segoe UI", 10, "bold"), text=f"клики: {self.app.cfg['clicks']}")


class BatteryStrip:
    CELL, H = 80, 28

    def __init__(self, app):
        self.app = app
        w = self.win = tk.Toplevel(app.root)
        w.overrideredirect(True)
        w.configure(bg=KEY)
        try:
            w.attributes("-transparentcolor", KEY)
        except Exception:
            pass
        w.attributes("-topmost", True)
        self.W = self.CELL * len(app.cfg["devices"])
        self.cv = tk.Canvas(w, width=self.W, height=self.H, bg=KEY, highlightthickness=0)
        self.cv.pack()
        hide_from_taskbar(w)
        self.place()

    def place(self):
        left, top, _, bottom = taskbar_screen_rect()
        h = max(24, bottom - top)
        y = top + max(0, (h - self.H) // 2)
        x = left + ClickStrip.W + 8
        self.win.geometry(f"+{x}+{y}")
        keep_topmost(self.win)

    def draw(self):
        self.cv.delete("all")
        for i, d in enumerate(self.app.cfg["devices"]):
            lvl = int(round(d["level"]))
            color = CRIMSON if lvl <= 10 else "#ffffff"
            bolt = "⚡" if d.get("charging") else ""
            self.cv.create_text(i * self.CELL + 4, self.H // 2, anchor="w", fill=color,
                                font=("Segoe UI Emoji", 11), text=f"{d['icon']} {lvl}%{bolt}")


class Settings:
    def __init__(self, app):
        self.app, self._loading = app, False
        w = self.win = tk.Toplevel(app.root)
        w.title("wincustom")
        w.geometry("1220x840")
        w.minsize(920, 640)
        w.configure(bg=BG)
        w.protocol("WM_DELETE_WINDOW", w.withdraw)
        self.setup_ttk(w)

        self.size = tk.IntVar(value=54)
        self.offset = tk.IntVar(value=0)
        self.sec, self.h24, self.year = (tk.BooleanVar() for _ in range(3))
        self.bat = tk.BooleanVar(value=app.cfg["battery_visible"])
        self.edit = tk.BooleanVar(value=False)
        self.sound_var = tk.StringVar(value=app.cfg.get("key_sound", "механика"))
        self.swatches = {}

        grid = tk.Frame(w, bg=BG)
        grid.pack(fill="both", expand=True, padx=16, pady=16)
        for c in range(3):
            grid.columnconfigure(c, weight=1, uniform="c")
        for r in range(2):
            grid.rowconfigure(r, weight=1, uniform="r")

        pc = Card(grid, "параметры часов")
        pc.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=(0, 10))
        b = pc.body
        self._slider(b, "размер", self.size, 24, 120)
        self._slider(b, "сдвиг времени", self.offset, -720, 720, clickable_reset=True)
        self._color_row(b, "цвет текста", "color")
        self._color_row(b, "цвет акцента", "accent")
        switch_row(b, "секунды", self.sec, self.change)
        switch_row(b, "24-часовой формат", self.h24, self.change)
        switch_row(b, "год в дате", self.year, self.change)
        switch_row(b, "показывать заряд", self.bat, self.battery_opts)
        switch_row(b, "режим перемещения", self.edit, lambda: app.set_edit_mode(self.edit.get()))

        cw = Card(grid, "погода в чернигове")
        cw.grid(row=0, column=1, columnspan=2, sticky="nsew", pady=(0, 10))
        self.weather_grid = tk.Frame(cw.body, bg=CARD)
        self.weather_grid.pack(fill="both", expand=True, pady=(4, 0))
        self.refresh_weather()

        hw = Card(grid, "продуктивность")
        hw.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        rings = tk.Frame(hw.body, bg=CARD)
        rings.pack(expand=True)
        self.g_gpu = RingGauge(rings, "gpu", size=82)
        self.g_cpu = RingGauge(rings, "cpu", size=82)
        self.g_ram = RingGauge(rings, "ram", size=82)
        self.g_gpu.pack(side="left", padx=4)
        self.g_cpu.pack(side="left", padx=4)
        self.g_ram.pack(side="left", padx=4)
        Pill(hw.body, "выйти", lambda: app.q.put(app.quit), fill="#3b111b", hover="#5c1626").pack(anchor="e", pady=(8, 0))
        self.refresh_sys()

        nt = Card(grid, "заметки")
        nt.grid(row=1, column=1, sticky="nsew", padx=(0, 10))
        self.notes = tk.Text(nt.body, bg=CARD2, fg=TXT, bd=0, height=7, font=("Segoe UI", 10))
        self.notes.pack(fill="both", expand=True)
        self.notes.insert("1.0", NOTES_PATH.read_text(encoding="utf-8") if NOTES_PATH.exists() else "")
        Pill(nt.body, "сохранить", self.save_notes, fill=SEL, hover=ACC).pack(anchor="e", pady=(8, 0))

        ac = Card(grid, "ачивки")
        ac.grid(row=1, column=2, sticky="nsew")
        top_ach = tk.Frame(ac.body, bg=CARD)
        top_ach.pack(fill="x", pady=(0, 6))
        self.g_ach = RingGauge(top_ach, "цель", size=84)
        self.g_ach.pack(side="left", padx=(0, 8))
        self.ach_lbl = tk.Label(top_ach, text="", bg=CARD, fg=TXT, justify="left", font=("Segoe UI", 9))
        self.ach_lbl.pack(side="left", fill="both", expand=True)

        self.ach_list = tk.Listbox(
            ac.body, bg=CARD2, fg=MUTED, selectbackground=CARD2,
            selectforeground=MUTED, bd=0, highlightthickness=0,
            font=("Segoe UI", 9, "bold"), activestyle="none"
        )
        self.ach_list.pack(fill="both", expand=True)

        self.load()
        self.refresh_achievements()

    def _slider(self, parent, title, var, frm, to, clickable_reset=False):
        row = tk.Frame(parent, bg=CARD)
        row.pack(fill="x")
        tk.Label(row, text=title, bg=CARD, fg=MUTED, font=("Segoe UI", 9)).pack(side="left")
        lbl = tk.Label(row, text="", bg=CARD, fg=CRIMSON if clickable_reset else TXT, font=("Segoe UI", 9),
                       cursor="hand2" if clickable_reset else "")
        lbl.pack(side="right")
        if title == "размер":
            self.size_lbl = lbl
        else:
            self.off_lbl = lbl
            lbl.bind("<Button-1>", lambda e: self.reset_offset())
        ttk.Scale(parent, from_=frm, to=to, variable=var, command=self.change,
                  style="Dark.Horizontal.TScale").pack(fill="x", pady=(2, 6))

    def _color_row(self, parent, text, key):
        f = tk.Frame(parent, bg=CARD)
        f.pack(fill="x", pady=2)
        tk.Label(f, text=text, bg=CARD, fg=TXT, font=("Segoe UI", 10)).pack(side="left")
        sw = tk.Canvas(f, width=40, height=20, bg=CARD, highlightthickness=0, cursor="hand2")
        sw.pack(side="right")
        sw.bind("<Button-1>", lambda e: self.pick(key))
        self.swatches[key] = sw

    def setup_ttk(self, w):
        st = ttk.Style(w)
        st.theme_use("clam")
        st.configure("Dark.Horizontal.TScale", background=ACC, troughcolor="#2b2428",
                     bordercolor=CARD, lightcolor=ACC, darkcolor=ACC)

    def refresh_weather(self):
        lat, lon = CHERNIHIV_COORDS
        items = fetch_hourly_weather(lat, lon)
        for child in self.weather_grid.winfo_children():
            child.destroy()
        for col_idx in range(8):
            self.weather_grid.columnconfigure(col_idx, weight=1, uniform="w")
        for row_idx in range(3):
            self.weather_grid.rowconfigure(row_idx, weight=1, uniform="wr")
        for idx, (hh, ico, temp) in enumerate(items[:24]):
            r, c = divmod(idx, 8)
            cell = tk.Frame(self.weather_grid, bg=CARD2, padx=4, pady=4)
            cell.grid(row=r, column=c, sticky="nsew", padx=2, pady=2)
            tk.Label(cell, text=hh, bg=CARD2, fg=MUTED, font=("Segoe UI", 8)).pack()
            tk.Label(cell, text=ico, bg=CARD2, fg=TXT, font=("Segoe UI Emoji", 13)).pack()
            tk.Label(cell, text=f"{temp:+d}°", bg=CARD2, fg=TXT, font=("Segoe UI", 9, "bold")).pack()

    def refresh_sys(self):
        cpu = ram = 0.0
        try:
            import psutil
            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory().percent
        except Exception:
            pass
        gpu = get_gpu_load()
        self.g_gpu.set_value(gpu)
        self.g_cpu.set_value(cpu)
        self.g_ram.set_value(ram)

    def refresh_achievements(self):
        clicks = self.app.cfg["clicks"]
        unlocked_set = set(self.app.cfg["unlocked"]) | {m for m in MILESTONES if clicks >= m}
        nxt = next((m for m in MILESTONES if clicks < m), MILESTONES[-1])
        pct = min(100.0, (clicks / nxt) * 100.0) if nxt else 100.0
        self.g_ach.set_value(pct, center_text=f"{pct:.0f}%")
        done_cnt = len(unlocked_set)
        self.ach_lbl.config(
            text=f"клики: {clicks}\nцель: {nxt}\nоткрыто: {done_cnt}/{len(MILESTONES)}"
        )
        self.ach_list.delete(0, "end")
        for idx, m in enumerate(MILESTONES):
            done = m in unlocked_set or clicks >= m
            mark = "✓" if done else "—"
            self.ach_list.insert("end", f"  {mark}  {m:,}".replace(",", " "))
            if done:
                self.ach_list.itemconfig(idx, bg=ACH_DONE_BG, fg=ACH_DONE_FG)

    def save_notes(self):
        NOTES_PATH.write_text(self.notes.get("1.0", "end-1c"), encoding="utf-8")

    def show(self):
        self.refresh_sys()
        self.refresh_weather()
        self.refresh_achievements()
        self.win.deiconify()
        self.win.lift()
        self.win.focus_force()
        dark_titlebar(self.win)

    def load(self):
        if not self.app.clocks:
            return
        self._loading = True
        c = self.app.clocks[0].cfg
        self.size.set(c["size"])
        self.size_lbl.config(text=str(c["size"]))
        self.offset.set(c["offset"])
        self.off_lbl.config(text=self.fmt_offset(c["offset"]))
        self.sec.set(c["seconds"])
        self.h24.set(c["h24"])
        self.year.set(c["year"])
        for k, sw in self.swatches.items():
            sw.delete("all")
            rrect(sw, 1, 1, 39, 19, 9, fill=c[k], outline="#5a1929")
        self._loading = False

    def change(self, *_):
        if self._loading or not self.app.clocks:
            return
        c = self.app.clocks[0].cfg
        c.update(
            size=int(float(self.size.get())),
            offset=int(round(float(self.offset.get()) / 5)) * 5,
            seconds=self.sec.get(),
            h24=self.h24.get(),
            year=self.year.get(),
        )
        self.size_lbl.config(text=str(c["size"]))
        self.off_lbl.config(text=self.fmt_offset(c["offset"]))
        self.app.clocks[0].apply()
        self.app.save()

    @staticmethod
    def fmt_offset(mins):
        if not mins:
            return "0 мин"
        sign = "+" if mins > 0 else "-"
        m = abs(mins)
        return f"{sign}{m // 60}ч {m % 60:02d}м"

    def reset_offset(self):
        self.offset.set(0)
        self.change()

    def pick(self, key):
        c = self.app.clocks[0].cfg
        _, hx = colorchooser.askcolor(color=c[key], parent=self.win)
        if hx:
            c[key] = hx
            self.load()
            self.app.clocks[0].apply()
            self.app.save()

    def battery_opts(self):
        self.app.cfg["battery_visible"] = self.bat.get()
        self.app.apply_battery_visibility()
        self.app.save()


class App:
    def __init__(self):
        self.cfg = load_config()
        self.q = queue.Queue()
        self.edit_mode = False
        self.root = tk.Tk()
        self.root.withdraw()

        fams = set(tkfont.families(root=self.root))
        self.label_font = next((c for c in ("Tenor Sans", "Segoe UI", "Arial") if c in fams), "TkDefaultFont")

        self.clicks_strip = ClickStrip(self)
        self.strip = BatteryStrip(self)
        self.clocks = [Clock(self, c) for c in self.cfg["clocks"]]
        self.settings = Settings(self)
        self.settings.show()

        self.hook = GlobalInputHook(lambda: self.q.put(self._on_global_input))
        self.hook.start()

        self.apply_battery_visibility()
        self.strip.draw()
        self.clicks_strip.draw()

        self.tray = self._make_tray()
        self.root.after(150, self._pump)
        self.root.after(1000, self._tick)

    def _on_global_input(self):
        self.cfg["clicks"] += 1
        unlocked_changed = False
        for m in MILESTONES:
            if self.cfg["clicks"] >= m and m not in self.cfg["unlocked"]:
                self.cfg["unlocked"].append(m)
                unlocked_changed = True
        if unlocked_changed or self.cfg["clicks"] % 25 == 0:
            try:
                save_clicks_store(self.cfg["clicks"], self.cfg["unlocked"])
            except Exception:
                pass
        self.clicks_strip.draw()
        self.settings.refresh_achievements()

    def set_edit_mode(self, enabled):
        self.edit_mode = enabled
        for c in self.clocks:
            c.set_edit_mode(enabled)

    def apply_battery_visibility(self):
        for win in (self.strip.win, self.clicks_strip.win):
            if self.cfg["battery_visible"]:
                win.deiconify()
                hide_from_taskbar(win)
            else:
                win.withdraw()
        if self.cfg["battery_visible"]:
            self.clicks_strip.place()
            self.strip.place()

    def save(self):
        self.cfg["key_sound"] = self.settings.sound_var.get()
        try:
            save_clicks_store(self.cfg["clicks"], self.cfg["unlocked"])
        except Exception:
            pass
        CONFIG_PATH.write_text(json.dumps(self.cfg, ensure_ascii=False, indent=2), encoding="utf-8")

    def _tick(self):
        for c in self.clocks:
            c.tick()
            if c.win.state() == "withdrawn":
                c.win.deiconify()
        if self.cfg["battery_visible"]:
            self.clicks_strip.place()
            self.strip.place()

        speedup = self.cfg.get("charge_speedup", 5)
        for d in self.cfg["devices"]:
            hours = float(d.get("hours", 4.0))
            rate = 100.0 / (hours * 3600.0 if hours > 0 else 4.0 * 3600.0)
            lvl = float(d.get("level", 100.0))
            if d.get("charging"):
                lvl = min(100.0, lvl + rate * speedup)
                if lvl >= 100.0:
                    d["charging"] = False
            else:
                lvl = max(1.0, lvl - rate)
                if lvl <= 1.0 and d.get("wired"):
                    d["charging"] = True
                    self._notify(d.get("name", "устройство"), "1%")
            d["level"] = lvl

        self.strip.draw()
        self.settings.refresh_sys()
        self.root.after(1000, self._tick)

    def _notify(self, title, msg):
        try:
            self.tray.notify(msg, title)
        except Exception:
            pass

    def _make_tray(self):
        try:
            img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            dr = ImageDraw.Draw(img)
            dr.ellipse((4, 4, 60, 60), fill=ACC)
            dr.text((22, 16), "w", fill="#ffffff")
            menu = pystray.Menu(
                pystray.MenuItem("настройки", lambda: self.q.put(self.settings.show), default=True),
                pystray.MenuItem("выход", lambda: self.q.put(self.quit)),
            )
            icon = pystray.Icon("WinCustom", img, "wincustom", menu)
            icon.run_detached()
            return icon
        except Exception as e:
            log_err(f"tray error: {e}")
            return None

    def _pump(self):
        while not self.q.empty():
            self.q.get_nowait()()
        self.root.after(100, self._pump)

    def quit(self):
        self.hook.stop()
        self.save()
        self.settings.save_notes()
        try:
            if self.tray:
                self.tray.stop()
        except Exception:
            pass
        self.root.quit()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    try:
        App().run()
    except Exception:
        log_err(traceback.format_exc())
        raise