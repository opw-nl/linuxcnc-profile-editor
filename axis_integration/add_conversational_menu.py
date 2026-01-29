# Conversational Profile Editor - profile-editor
# Author: Oscar Wilbers (2026)
#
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

_SETTINGS_DEFAULTS = {
    "script": "~/linuxcnc/conversational/axis_integration/run_profiler.sh",
    "menu_name": "Conversational",
    "menu_label": "Profile (OD / ID)",
}

def _load_settings():
    settings = dict(_SETTINGS_DEFAULTS)
    settings_path = os.path.expanduser(
        "~/linuxcnc/conversational/axis_integration/menusettings.txt"
    )
    try:
        with open(settings_path, "r") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                if key in settings:
                    settings[key] = value
    except Exception:
        pass
    return settings

def _run_profiler():
    settings = _load_settings()
    script_path = os.path.expanduser(settings["script"])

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
        settings = _load_settings()
        menu_name = settings["menu_name"]
        menu_label = settings["menu_label"]

        if _menu_has_label(menubar_path, menu_name):
            print("USER_COMMAND_FILE: Conversational menu already present")
            return

        # Create submenu (Tkinter object is fine here; it creates a Tcl menu widget)
        conv = tk.Menu(tl, tearoff=0)
        conv.add_command(label=menu_label, command=_run_profiler)

        # Add it to the *existing* AXIS menubar using Tcl calls
        root_window.tk.call(
            menubar_path, "add", "cascade",
            "-label", menu_name,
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