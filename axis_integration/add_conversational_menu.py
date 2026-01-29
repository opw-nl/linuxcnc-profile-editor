# USER_COMMAND_FILE for AXIS (runs inside AXIS)
# Adds a "Conversational" menu to the existing AXIS menubar (.menu)
# without replacing the standard menus.

try:
    import Tkinter as tk  # AXIS typically Python2
except ImportError:
    import tkinter as tk

import os
import subprocess

root_window = globals().get("root_window")

def _run_profiler():
    script = "~/linuxcnc/conversational/axis_integration/run_profiler.sh"
    script_path = os.path.expanduser(script)

    subprocess.Popen([script_path])

def _menu_has_label(menupath, label):
    """Return True if a cascade entry with given label already exists."""
    try:
        end = root_window.tk.call(menupath, "index", "end")
        if end in ("none", "", None):
            return False
        end = int(end)
        for i in range(end + 1):
            typ = root_window.tk.call(menupath, "type", i)
            if typ == "cascade":
                lab = root_window.tk.call(menupath, "entrycget", i, "-label")
                if lab == label:
                    return True
    except Exception:
        pass
    return False

def _install_menu(tries=200):
    if root_window is None:
        print("USER_COMMAND_FILE: root_window not injected")
        return

    try:
        tl = root_window._root()  # real Tk toplevel "."
        menubar_path = tl.cget("menu") or ""
        if not menubar_path:
            if tries > 0:
                root_window.after(200, lambda: _install_menu(tries - 1))
            else:
                print("USER_COMMAND_FILE: menubar not ready; giving up")
            return

        # Prevent duplicates
        if _menu_has_label(menubar_path, "Conversational"):
            print("USER_COMMAND_FILE: Conversational menu already present")
            return

        # Create submenu (Tkinter object is fine here; it creates a Tcl menu widget)
        conv = tk.Menu(tl, tearoff=0)
        conv.add_command(label="Profile (OD / ID)", command=_run_profiler)

        # Add it to the *existing* AXIS menubar using Tcl calls
        root_window.tk.call(
            menubar_path, "add", "cascade",
            "-label", "Conversational",
            "-menu", conv._w
        )

        print("USER_COMMAND_FILE: Conversational menu installed")
        return

    except Exception as e:
        if tries > 0:
            root_window.after(200, lambda: _install_menu(tries - 1))
        else:
            print("USER_COMMAND_FILE: failed to add menu:", repr(e))

# Delay until AXIS has constructed its GUI/menubar
if root_window is not None:
    root_window.after(500, _install_menu)
else:
    print("USER_COMMAND_FILE: root_window not injected")