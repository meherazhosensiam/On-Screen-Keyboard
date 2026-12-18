#!/usr/bin/env python3
"""
On-Screen Keyboard - a full Python (tkinter) replica of the Windows On-Screen Keyboard.

Run:        python on_screen_keyboard.py
Demo mode:  python on_screen_keyboard.py --demo   (types into a built-in text box)

How it works on Windows
  * Keys are sent to the app that has focus (this window never steals focus).
  * Real key-down / key-up events with scan codes, so shortcuts work:
    Ctrl+C, Ctrl+V, Ctrl+Z, Alt+Tab, Alt+F4, Win+R, Win+D, Shift+Arrows ...
  * Hold a key down with the mouse and it auto-repeats, like a real keyboard.

Modifiers (Shift, Ctrl, Alt, Win)
  * Click once      -> sticky for the next key (blue)
  * Double-click    -> locked until you click it again (orange)
  * Right-click     -> tap the key alone (e.g. right-click Win opens Start,
                       right-click Alt highlights the menu bar)

Other keys
  * Fn   -> turns the number row into F1..F12
  * Nav  -> shows / hides a numeric keypad
  * Mv Up / Mv Dn -> move the keyboard to top / bottom of the screen
  * Dock -> stretch across the bottom of the screen (click again to restore)
  * Fade -> make the keyboard translucent
  * Options -> always-on-top toggle
The window is resizable: drag its edges and everything scales.

Note: Ctrl+Alt+Del cannot be sent by any program (Windows blocks it).
Only the standard library is used.
"""
import sys
import time
import tkinter as tk
from tkinter import messagebox

IS_WINDOWS = sys.platform.startswith("win")
DEMO = (not IS_WINDOWS) or ("--demo" in sys.argv)

if IS_WINDOWS:
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    ULONG_PTR = ctypes.c_size_t

    class MOUSEINPUT(ctypes.Structure):
        _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG),
                    ("mouseData", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
                    ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD),
                    ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
                    ("dwExtraInfo", ULONG_PTR)]

    class HARDWAREINPUT(ctypes.Structure):
        _fields_ = [("uMsg", wintypes.DWORD), ("wParamL", wintypes.WORD),
                    ("wParamH", wintypes.WORD)]

    class _INPUTUNION(ctypes.Union):
        _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("hi", HARDWAREINPUT)]

    class INPUT(ctypes.Structure):
        _anonymous_ = ("u",)
        _fields_ = [("type", wintypes.DWORD), ("u", _INPUTUNION)]

    INPUT_KEYBOARD = 1
    KEYEVENTF_EXTENDEDKEY = 0x0001
    KEYEVENTF_KEYUP = 0x0002


def send_vk(vk, down, ext=False):
    """Send one real key-down or key-up event (with scan code) on Windows."""
    scan = user32.MapVirtualKeyW(vk, 0)
    flags = (KEYEVENTF_EXTENDEDKEY if ext else 0) | (0 if down else KEYEVENTF_KEYUP)
    inp = INPUT(type=INPUT_KEYBOARD)
    inp.ki = KEYBDINPUT(wVk=vk, wScan=scan, dwFlags=flags, time=0, dwExtraInfo=0)
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))


# ---------------------------------------------------------------- appearance
U = 58
GAP = 3
KEY_H = 54
PRED_H = 44
BG = "#1f1f1f"
KEY = "#2d2d2d"
KEY_HOVER = "#3c3c3c"
KEY_DOWN = "#e6e6e6"
KEY_ONCE = "#4a8fe0"      # sticky for next key
KEY_LOCK = "#d9822b"      # locked
FG = "#ffffff"
FG_DIM = "#9a9a9a"
FONT_NAME = "Segoe UI"

# ---------------------------------------------------------------- key model
MOD = "mod"


def K(label, vk=None, w=1.0, shift=None, ext=False, kind="key", fk=None):
    return dict(label=label, vk=vk, w=w, shift=shift, ext=ext, kind=kind, fk=fk)


def L(ch):
    return K(ch, ord(ch.upper()))


def D(ch, shifted, fk):
    return K(ch, ord(ch), shift=shifted, fk=fk)


F = lambda n: ("F%d" % n, 0x6F + n)

ROW1 = [
    K("Esc", 0x1B), K("`", 0xC0, shift="~"),
    D("1", "!", F(1)), D("2", "@", F(2)), D("3", "#", F(3)), D("4", "$", F(4)),
    D("5", "%", F(5)), D("6", "^", F(6)), D("7", "&", F(7)), D("8", "*", F(8)),
    D("9", "(", F(9)), D("0", ")", F(10)),
    K("-", 0xBD, shift="_", fk=F(11)), K("=", 0xBB, shift="+", fk=F(12)),
    K("\u232b", 0x08, 1.5),
]
ROW2 = [
    K("Tab", 0x09, 1.5),
    *[L(c) for c in "qwertyuiop"],
    K("[", 0xDB, shift="{"), K("]", 0xDD, shift="}"), K("\\", 0xDC, shift="|"),
    K("Del", 0x2E, 1.0, ext=True),
]
ROW3 = [
    K("Caps", 0x14, 2.0, kind="caps"),
    *[L(c) for c in "asdfghjkl"],
    K(";", 0xBA, shift=":"), K("'", 0xDE, shift='"'),
    K("Enter", 0x0D, 2.5),
]
ROW4 = [
    K("Shift", 0x10, 2.5, kind=MOD),
    *[L(c) for c in "zxcvbnm"],
    K(",", 0xBC, shift="<"), K(".", 0xBE, shift=">"), K("/", 0xBF, shift="?"),
    K("\u2227", 0x26, 1.0, ext=True),
    K("Shift", 0x10, 2.0, kind=MOD),
]
ROW5 = [
    K("Fn", None, 1.0, kind="fn"), K("Ctrl", 0x11, 1.0, kind=MOD),
    K("\u229e", 0x5B, 1.0, kind=MOD, ext=True), K("Alt", 0x12, 1.0, kind=MOD),
    K(" ", 0x20, 5.0),
    K("Alt", 0x12, 1.0, kind=MOD), K("Ctrl", 0x11, 1.0, kind=MOD),
    K("<", 0x25, 1.0, ext=True), K("\u2228", 0x28, 1.0, ext=True),
    K(">", 0x27, 1.0, ext=True), K("\u2630", 0x5D, 1.5, ext=True),
]
LEFT = [ROW1, ROW2, ROW3, ROW4, ROW5]
RIGHT = [
    [K("Home", 0x24, ext=True), K("PgUp", 0x21, ext=True), K("Nav", None, kind="nav")],
    [K("End", 0x23, ext=True), K("PgDn", 0x22, ext=True), K("Mv Up", None, kind="mvup")],
    [K("Insert", 0x2D, ext=True), K("Pause", 0x13), K("Mv Dn", None, kind="mvdn")],
    [K("PrtScn", 0x2C), K("ScrLk", 0x91), K("Dock", None, kind="dock")],
    [K("Options", None, kind="options"), K("Help", None, kind="help"),
     K("Fade", None, kind="fade")],
]
NUMPAD = [
    [K("Num", 0x90), K("/", 0x6F), K("*", 0x6A), K("-", 0x6D)],
    [K("7", 0x67), K("8", 0x68), K("9", 0x69), K("+", 0x6B)],
    [K("4", 0x64), K("5", 0x65), K("6", 0x66), K("Enter", 0x0D, ext=True)],
    [K("1", 0x61), K("2", 0x62), K("3", 0x63)],
    [K("0", 0x60, 2.0), K(".", 0x6E)],
]

MOD_NAME = {"Shift": "shift", "Ctrl": "ctrl", "Alt": "alt", "\u229e": "win"}
MOD_ORDER = [("shift", 0x10, False), ("ctrl", 0x11, False),
             ("alt", 0x12, False), ("win", 0x5B, True)]
MOD_VK = {n: (vk, ext) for n, vk, ext in MOD_ORDER}

WORDS = ("the be to of and a in that have it for not on with he as you do at this "
         "but his by from they we say her she or an will my one all would there "
         "their what so up out if about who get which go me when make can like "
         "time no just him know take people into year your good some could them "
         "see other than then now look only come its over think also back after "
         "use two how our work first well way even new want because any these "
         "give day most us said should such still site security python keyboard "
         "system server network request response password").split()
DEFAULT_SUGGEST = ["So", "Some", "Site", "See", "Should", "Such", "Still", "Said"]


# ---------------------------------------------------------------- app
class Keyboard:
    def __init__(self, root):
        self.root = root
        self.mod = {"shift": 0, "ctrl": 0, "alt": 0, "win": 0}   # 0 off, 1 once, 2 locked
        self.last_click = {}
        self.caps = bool(user32.GetKeyState(0x14) & 1) if IS_WINDOWS else False
        self.fn = False
        self.numpad = False
        self.docked = False
        self.saved_geo = None
        self.buffer = ""
        self.keys = []
        self.pred_keys = []
        self.hover = None
        self.down = None
        self.held = None
        self.rep_job = None
        self.faded = False
        self.topmost = True
        self.sx = self.sy = self.fs = 1.0

        root.title("On-Screen Keyboard")
        root.configure(bg=BG)
        root.attributes("-topmost", True)
        root.resizable(True, True)

        self._build_layout()
        self.canvas = tk.Canvas(root, width=self.base_w, height=self.base_h, bg=BG,
                                highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        if DEMO:
            self.demo = tk.Text(root, height=4, bg="#111", fg="#eee",
                                insertbackground="#eee", font=("Consolas", 12),
                                takefocus=0)
            self.demo.pack(fill="x")
            self.demo.insert("1.0", "Demo mode: click the keys above to type here.\n")

        root.minsize(int(self.base_w * 0.4), int(self.base_h * 0.4) + (90 if DEMO else 0))
        self.canvas.bind("<Configure>", self._resize)
        self.canvas.bind("<Motion>", lambda e: self._set_hover(self._hit(e)))
        self.canvas.bind("<Leave>", lambda e: self._set_hover(None))
        self.canvas.bind("<ButtonPress-1>", self._press)
        self.canvas.bind("<ButtonRelease-1>", self._release)
        self.canvas.bind("<ButtonPress-3>", self._right_click)

        root.update_idletasks()
        if IS_WINDOWS:
            self._no_activate()

    def _no_activate(self):
        hwnd = user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
        GWL_EXSTYLE, WS_EX_NOACTIVATE = -20, 0x08000000
        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_NOACTIVATE)

    # ------------------------------------------------------------ layout
    def _build_layout(self):
        self.keys = []
        self.pred_keys = []
        right_x = 15.7 * U
        np_x = right_x + 3 * 1.1 * U + 0.3 * U
        self.base_w = (np_x + 4 * U if self.numpad else right_x + 3.3 * U) + 8
        self.base_h = PRED_H + 6 + 5 * (KEY_H + GAP) + 10
        pw = (self.base_w - 8) / 8
        for i in range(8):
            self.keys.append(self._mk(K(DEFAULT_SUGGEST[i], kind="pred"),
                                      4 + i * pw, 3, pw - GAP, PRED_H - 6))
        self.pred_keys = self.keys[:8]
        y0 = PRED_H + 6

        def place(rows, x0, unit):
            for r, row in enumerate(rows):
                x = x0
                for spec in row:
                    self.keys.append(self._mk(spec, x, y0 + r * (KEY_H + GAP),
                                              spec["w"] * unit - GAP, KEY_H))
                    x += spec["w"] * unit

        place(LEFT, 4.0, U)
        place(RIGHT, right_x, 1.1 * U)
        if self.numpad:
            place(NUMPAD, np_x, U)

    @staticmethod
    def _mk(spec, x, y, w, h):
        k = dict(spec)
        k.update(x=x, y=y, w=w, h=h, items=[])
        return k

    def _resize(self, e):
        self.sx = max(e.width, 50) / self.base_w
        self.sy = max(e.height, 50) / self.base_h
        self.fs = min(self.sx, self.sy)
        self._redraw_all()

    # ------------------------------------------------------------ drawing
    def _font(self, size, bold=False):
        return (FONT_NAME, max(6, int(size * self.fs)), "bold" if bold else "normal")

    def _state(self, k):
        kind = k["kind"]
        if kind == "caps":
            return 1 if self.caps else 0
        if kind == MOD:
            return self.mod[MOD_NAME[k["label"]]]
        if kind == "fn":
            return 1 if self.fn else 0
        if kind == "nav":
            return 1 if self.numpad else 0
        return 0

    def _face(self, k):
        lab = k["label"]
        if k["kind"] == "key" and self.fn and k["fk"]:
            return k["fk"][0], None
        if len(lab) == 1 and lab.isalpha():
            up = (self.mod["shift"] > 0) != self.caps
            return (lab.upper() if up else lab), None
        if k["shift"]:
            if self.mod["shift"] > 0:
                return k["shift"], lab
            return lab, k["shift"]
        return lab, None

    def _draw(self, k):
        c = self.canvas
        for item in k["items"]:
            c.delete(item)
        st = self._state(k)
        if k is self.down:
            fill, fg, dim = KEY_DOWN, "#000", "#444"
        elif st == 2:
            fill, fg, dim = KEY_LOCK, FG, FG
        elif st == 1:
            fill, fg, dim = KEY_ONCE, FG, FG
        elif k is self.hover:
            fill, fg, dim = KEY_HOVER, FG, FG_DIM
        else:
            fill, fg, dim = KEY, FG, FG_DIM
        x, y = k["x"] * self.sx, k["y"] * self.sy
        w, h = k["w"] * self.sx, k["h"] * self.sy
        items = [c.create_rectangle(x, y, x + w, y + h, fill=fill, outline="")]
        main, small = self._face(k)
        pad = 7 * self.fs
        if k["kind"] == "pred":
            items.append(c.create_text(x + 8 * self.fs, y + h / 2, text=k["label"],
                                       fill=fg, font=self._font(14), anchor="w"))
        elif small:
            items.append(c.create_text(x + 8 * self.fs, y + 6 * self.fs, text=small,
                                       fill=dim, font=self._font(10), anchor="nw"))
            items.append(c.create_text(x + w / 2 - 2 * self.fs, y + h - 7 * self.fs,
                                       text=main, fill=fg, font=self._font(13), anchor="s"))
        elif len(main) <= 1:
            items.append(c.create_text(x + w / 2, y + h / 2, text=main, fill=fg,
                                       font=self._font(15)))
        else:
            items.append(c.create_text(x + pad, y + 8 * self.fs, text=main, fill=fg,
                                       font=self._font(12), anchor="nw"))
        k["items"] = items

    def _redraw_all(self):
        for k in self.keys:
            self._draw(k)

    # ------------------------------------------------------------ mouse
    def _hit(self, e):
        x, y = e.x / self.sx, e.y / self.sy
        for k in self.keys:
            if k["x"] <= x <= k["x"] + k["w"] and k["y"] <= y <= k["y"] + k["h"]:
                return k
        return None

    def _set_hover(self, k):
        if k is self.hover:
            return
        old, self.hover = self.hover, k
        for kk in (old, k):
            if kk:
                self._draw(kk)

    @staticmethod
    def _is_typing_key(k):
        return k["kind"] == "key" and (k["vk"] is not None)

    def _press(self, e):
        k = self._hit(e)
        self.down = k
        if not k:
            return
        self._draw(k)
        if self._is_typing_key(k):
            self._key_down(k, first=True)
            self.rep_job = self.root.after(450, self._repeat)

    def _release(self, e):
        k, self.down = self.down, None
        if self.rep_job:
            self.root.after_cancel(self.rep_job)
            self.rep_job = None
        if not k:
            return
        self._draw(k)
        if self._is_typing_key(k):
            self._key_up()
        elif k is self._hit(e):
            self.fire(k)

    def _right_click(self, e):
        """Right-click a modifier = tap it alone (Win -> Start menu, Alt -> menu bar)."""
        k = self._hit(e)
        if k and k["kind"] == MOD and not DEMO:
            vk, ext = MOD_VK[MOD_NAME[k["label"]]]
            send_vk(vk, True, ext)
            send_vk(vk, False, ext)

    def _repeat(self):
        if self.held and self.down is self.held["key"]:
            self._emit_repeat(self.held["key"])
            self.rep_job = self.root.after(40, self._repeat)

    # ------------------------------------------------------------ typing
    def _vk_of(self, k):
        return k["fk"][1] if (self.fn and k["fk"]) else k["vk"]

    def _key_down(self, k, first):
        mods = [m for m in MOD_ORDER if self.mod[m[0]] > 0]
        self.held = dict(key=k, mods=mods)
        if DEMO:
            self._demo_key(k)
        else:
            for _, vk, ext in mods:
                send_vk(vk, True, ext)
            if mods:
                time.sleep(0.02)
            send_vk(self._vk_of(k), True, k["ext"])
        self._track(k)

    def _emit_repeat(self, k):
        if DEMO:
            self._demo_key(k)
        else:
            send_vk(self._vk_of(k), True, k["ext"])
        self._track(k)

    def _key_up(self):
        h, self.held = self.held, None
        if not h:
            return
        if not DEMO:
            send_vk(self._vk_of(h["key"]), False, h["key"]["ext"])
            if h["mods"]:
                time.sleep(0.02)
            for _, vk, ext in reversed(h["mods"]):
                send_vk(vk, False, ext)
        for n in self.mod:           # one-shot modifiers are used up; locked ones stay
            if self.mod[n] == 1:
                self.mod[n] = 0
        self._redraw_all()
        self._update_predictions()

    def _track(self, k):
        lab = k["label"]
        combo = any(self.mod[n] > 0 for n in ("ctrl", "alt", "win"))
        if len(lab) == 1 and lab.isalpha() and not combo and not self.fn:
            up = (self.mod["shift"] > 0) != self.caps
            self.buffer += lab.upper() if up else lab
        elif lab == "\u232b":
            self.buffer = self.buffer[:-1]
        else:
            self.buffer = ""

    def _demo_key(self, k):
        t, lab = self.demo, k["label"]
        shifted = self.mod["shift"] > 0
        if self.fn and k["fk"]:
            return
        if lab == "\u232b":
            t.delete("insert-1c")
        elif lab == "Enter":
            t.insert("insert", "\n")
        elif lab == "Tab":
            t.insert("insert", "\t")
        elif lab == " ":
            t.insert("insert", " ")
        elif lab == "Del":
            t.delete("insert")
        elif len(lab) == 1 and lab.isalpha():
            t.insert("insert", lab.upper() if shifted != self.caps else lab)
        elif len(lab) == 1:
            t.insert("insert", k["shift"] if (shifted and k["shift"]) else lab)
        t.see("insert")

    def _tap(self, vk, ext=False):
        send_vk(vk, True, ext)
        send_vk(vk, False, ext)

    def _type_text(self, text):
        for ch in text:
            if DEMO:
                self.demo.insert("insert", ch)
            elif ch == " ":
                self._tap(0x20)
            else:
                up = ch.isupper()
                if up:
                    send_vk(0x10, True)
                self._tap(ord(ch.upper()))
                if up:
                    send_vk(0x10, False)

    # ------------------------------------------------------------ non-typing keys
    def fire(self, k):
        kind, lab = k["kind"], k["label"]
        if kind == "pred":
            return self._use_prediction(lab)
        if kind == MOD:
            name, now = MOD_NAME[lab], time.time()
            st = self.mod[name]
            if st == 1 and now - self.last_click.get(name, 0) < 0.45:
                self.mod[name] = 2          # double-click = lock
            elif st == 0:
                self.mod[name] = 1
            else:
                self.mod[name] = 0
            self.last_click[name] = now
            return self._redraw_all()
        if kind == "caps":
            if not DEMO:
                self._tap(0x14)
            self.caps = not self.caps
            return self._redraw_all()
        if kind == "fn":
            self.fn = not self.fn
            return self._redraw_all()
        if kind == "nav":
            return self._toggle_numpad()
        if kind == "fade":
            self.faded = not self.faded
            self.root.attributes("-alpha", 0.5 if self.faded else 1.0)
        elif kind == "options":
            self.topmost = not self.topmost
            self.root.attributes("-topmost", self.topmost)
            messagebox.showinfo("Options",
                                "Always on top: " + ("ON" if self.topmost else "OFF"))
        elif kind == "help":
            messagebox.showinfo(
                "Help",
                "Click a key to type; hold it to repeat.\n\n"
                "Shift / Ctrl / Alt / Win:\n"
                "  click = sticky for next key (blue)\n"
                "  double-click = lock (orange)\n"
                "  right-click = tap alone (Win -> Start menu)\n\n"
                "Shortcuts: click Ctrl, then C (copy), V (paste), Z (undo)...\n"
                "Fn = F1..F12 on the number row. Nav = numeric keypad.\n"
                "Mv Up / Mv Dn move the keyboard, Dock stretches it along the "
                "bottom, Fade makes it translucent.\n"
                "Resize the window by dragging its edges.")
        elif kind in ("mvup", "mvdn"):
            self._move(top=(kind == "mvup"))
        elif kind == "dock":
            self._dock()

    def _toggle_numpad(self):
        self.numpad = not self.numpad
        self.canvas.delete("all")
        self._build_layout()
        h = self.root.winfo_height()
        w = int(self.base_w * (h - (90 if DEMO else 0)) / self.base_h)
        self.root.geometry("%dx%d" % (w, h))
        self._redraw_all()

    def _move(self, top):
        self.root.update_idletasks()
        sh = self.root.winfo_screenheight()
        y = 0 if top else sh - self.root.winfo_height() - 60
        self.root.geometry("+%d+%d" % (self.root.winfo_x(), max(0, y)))

    def _dock(self):
        if self.docked:
            if self.saved_geo:
                self.root.geometry(self.saved_geo)
            self.docked = False
            return
        self.saved_geo = self.root.geometry()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        h = min(int(sw * self.base_h / self.base_w), int(sh * 0.45))
        self.root.geometry("%dx%d+0+%d" % (sw, h, sh - h - 60))
        self.docked = True

    # ------------------------------------------------------------ predictions
    def _update_predictions(self):
        if self.buffer:
            m = [w for w in WORDS if w.startswith(self.buffer.lower())
                 and w != self.buffer.lower()]
            if self.buffer[:1].isupper():
                m = [w.capitalize() for w in m]
            sugg = (m + [""] * 8)[:8]
        else:
            sugg = DEFAULT_SUGGEST
        for k, s in zip(self.pred_keys, sugg):
            k["label"] = s
            self._draw(k)

    def _use_prediction(self, word):
        if not word:
            return
        for _ in self.buffer:
            if DEMO:
                self.demo.delete("insert-1c")
            else:
                self._tap(0x08)
        self._type_text(word + " ")
        self.buffer = ""
        self._update_predictions()


def main():
    root = tk.Tk()
    Keyboard(root)
    root.mainloop()


if __name__ == "__main__":
    main()
