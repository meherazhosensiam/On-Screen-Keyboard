# On-Screen Keyboard (Python / Tkinter)

A lightweight, pure-Python replica of the Windows On-Screen Keyboard built entirely with the Python standard library (`tkinter` and `ctypes`).

---

## Features

- **Zero External Dependencies:** Uses only Python's standard library.
- **Focus-Safe on Windows:** Uses `WS_EX_NOACTIVATE` so clicking keys never steals focus from the active application.
- **Real Keyboard Events:** Dispatches real key-down / key-up events with scan codes via the Windows `SendInput` API, meaning full system shortcuts work (`Ctrl+C`, `Ctrl+V`, `Ctrl+Z`, `Alt+Tab`, `Alt+F4`, `Win+R`, `Win+D`, `Shift+Arrows`, etc.).
- **Auto-Repeat:** Holding a key down with the mouse repeats the keystroke just like a physical keyboard.
- **Word Predictions:** Includes a built-in predictive text bar across the top with click-to-complete suggestions.
- **Fully Resizable:** Drag the window edges to scale the keyboard layout and fonts smoothly.
- **Demo Mode:** Works cross-platform (or on Windows with `--demo`) by typing into a built-in text box.

---

## Requirements

- **Python 3.x** (with `tkinter` installed, which is included by default on Windows).
- **OS:**
  - **Windows:** Full functionality (global keystroke injection into any focused window).
  - **macOS / Linux:** Automatically runs in **Demo Mode**.

---

## Usage

### Standard Mode (Windows)
```bash
python on_screen_keyboard.py
```

### Demo Mode
Types into a built-in text area at the bottom of the window (useful for testing without affecting other apps):
```bash
python on_screen_keyboard.py --demo
```

---

## Controls & Modifier Keys

### Modifiers (`Shift`, `Ctrl`, `Alt`, `Win`)
- **Single-click:** Sticky for the next key press (**Blue**).
- **Double-click:** Locked until clicked again (**Orange**).
- **Right-click:** Tap the modifier key alone (e.g., right-click `Win` to open the Start menu, or right-click `Alt` to highlight a window's menu bar).

### Special & Utility Keys
| Key | Action |
| :--- | :--- |
| **Fn** | Toggles the number row between standard digits/symbols and `F1`–`F12`. |
| **Nav** | Shows or hides the numeric keypad. |
| **Mv Up / Mv Dn** | Snaps the keyboard to the top or bottom of the screen. |
| **Dock** | Stretches the keyboard across the bottom of the screen (click again to restore). |
| **Fade** | Toggles window translucency (`50%` opacity). |
| **Options** | Toggles the **Always on Top** window attribute. |
| **Help** | Displays a quick-reference dialog inside the app. |

---

## Limitations

- **`Ctrl+Alt+Del`:** Cannot be sent programmatically by any application because Windows blocks it for security reasons.
- **Elevated Windows:** To type into applications running as Administrator, this script must also be run from an elevated (Administrator) terminal.
- **Non-Windows Platforms:** Global key injection is implemented specifically for the Windows API (`user32.SendInput`). On macOS and Linux, the app defaults to Demo Mode.
