# Conversational Profile Lathe Editor

Version **1.1.0**.

A lightweight Tk-based conversational editor for lathe profiles, designed for **LinuxCNC / PathPilot** style workflows.

It lets you **sketch, edit, and preview turning profiles interactively**, then generates a **G71 or G72 roughing cycle with a G70 finish pass**. All core functionality uses only the Python standard library (Tk), so it can be dropped directly into a AXIS environment.

Credit for the LinuxCNC G71/G72 feedback and parameter cleanup: [dredivan](https://www.forum.linuxcnc.org/cb-profile/dredivan).

Optional DXF / 3MF import is supported via external libraries.

Built for my own use, but then realised that others might like it too. But then spent way too much time on clean up... Keep in mind, my knowledge of LinuxCNC is fairly basic! In addition, this in only tested and used with Axis so far. Send to linux might not work in other ui's. 

See the basic step-by-step tutorial in [examples/WORKFLOW.md](examples/WORKFLOW.md).

---

## ⚠️ Warning

**Use at your own risk.** This tool is provided as-is with light testing. The 1.1.0 retract/arc-extent/D-I letter changes have **not yet been run on a real machine**. Always:
- **Test your code on a safe machine first** (simulation or dry run)
- **Verify the G-code output** before running on your actual workpiece
- **Monitor the first pass** before running unattended
- **Back up your LinuxCNC configuration** before integrating with AXIS

Errors in profile definition, cycle parameters, or tool setup can result in broken tools, damaged parts, machine damage or worse, in imploded ego.

---

## Quick Install

### 1. Copy to LinuxCNC

```bash
cp -r conversational ~/linuxcnc/
```

This creates `~/linuxcnc/conversational/` with all necessary files.

### 2. Test Standalone

```bash
cd ~/linuxcnc/conversational
python3 profiler.py
```

You should see the Conversational Profile GUI launch.

### 3. (Optional) Integrate with AXIS

Edit your AXIS machine INI file:

```bash
nano ~/.linuxcnc/configs/YOUR_CONFIG_NAME/YOUR_CONFIG_NAME.ini
```

Add or create a `[FILTER]` section:

```ini
[FILTER]
USER_COMMAND_FILE = ~/linuxcnc/conversational/axis_integration/add_conversational_menu.py
```

After restarting AXIS, you'll see a new **Conversational** menu with an option to launch the Profile Editor.

---

## Design Goals

This tool is intentionally **not** a full CAD/CAM system. The goals are:

- Fast, direct profile creation for **turning**
- A **canvas-first workflow** (draw and adjust visually, not by typing coordinates)
- Safe output for LinuxCNC canned cycles (monotonic Z, valid arcs)
- Minimal dependencies, suitable for machine-side use
- Clear separation between **editor/UI** and **G-code generation**

---

## Key Features

### Profile Editing
- Interactive canvas-based editor
- Add points by clicking in **LINES mode**
- Fillets (C) and chamfers (A) applied per-corner
- Optional arc segments using radius (R)
- Segment list with live synchronization to the canvas
- Clean-slate delete: start from an empty profile at any time
- Optionalle pick up were you left off, state is saved automatically

### Drawing Aids
- Shift modifier for **angle constraint** (0° / 45° / 90°)
- Optional snap-to-grid (configurable step size)
- Rubber-band preview while drawing
- Clear mode indicator and cursor feedback

### Navigation
- Pan by dragging
- Mouse-wheel zoom **about cursor** (anchor-preserving)
- Stable stock envelope prevents jumpy zooming
- Fixed stock length for predictable view bounds

### Import & Tracing
- DXF import (LWPOLYLINE / POLYLINE, optional LINE/ARC stitching)
- 3MF / STL outline projection via trimesh
- Imported outlines can be:
  - Applied as editable profile points, or
  - Used as a **background template** (recommended) for manual tracing
- See `examples/` folder for sample files with proper attribution

### Output
- Generates:
  - G71 (longitudinal) or G72 (facing) roughing
  - G70 finish pass
- Roughing cycle format (native LinuxCNC 2.9, not PathPilot):
   - L-shaped `G0 X` then `G0 Z` approach (OD; ID is Z then X)
   - `G71/G72 Q... D... I... R... F...` — **D = remaining distance to profile** (finish stock), **I = cutting increment** (DOC), **R = retract**
   - Explicit retract between G71/G72 and G70 so finish does not rapid diagonally through stock
   - Start/retract X includes G2/G3 bulge past endpoints
- PathPilot uses a different G71 letter set; this generator follows the [LinuxCNC 2.9 G71/G72 docs](https://linuxcnc.org/docs/2.9/html/gcode/g-code.html#gcode:g71-g72) only.
- Supports OD / ID, G7 (diameter) or G8 (radius)
- Automatic validation to prevent:
  - Non-monotonic Z paths
  - Invalid arc radii

---

## System Requirements

- **Python 3.9+** with tkinter
- **Linux with LinuxCNC** (or standalone use)

### Verify Python and Tkinter

```bash
python3 --version
python3 -c "import tkinter; print('tkinter OK')"
```

**If tkinter is missing:**
- **Ubuntu/Debian:** `sudo apt install python3-tk`
- **Fedora:** `sudo dnf install python3-tkinter`
- **macOS:** Download Python from python.org (includes tkinter)

---

## Optional Dependencies

For DXF and 3MF import support, install additional packages:

```bash
# On standard systems:
pip3 install --user ezdxf trimesh

# On LinuxCNC (newer Debian with pip restrictions):
pip3 install --break-system-packages ezdxf trimesh
```

Verify installation:

```bash
python3 -c "import ezdxf, trimesh, shapely; print('All modules installed')"
```

**Package purposes:**
- DXF import → `ezdxf`
- 3MF import → `trimesh`, `networkx`, `lxml`
- Non-convex outline extraction → `shapely`

---

## Usage Overview

### 1. Set Stock and Cycle Parameters
- Stock diameter and length
- Safe clearances
- G71 (OD/ID turning) or G72 (facing)
- DOC, retract, finish allowance, feeds, spindle

### 2. Create the Profile
- Optionally import DXF, STL, or 3MF to use as background image
- Use **LINES mode** to click points directly on the canvas
- Z is enforced monotonic (required for LinuxCNC canned cycles)
- Hold **Shift** to constrain angles (horizontal / vertical / 45°)
- Optional snap-to-grid for precise placement

### 3. Add Corners and Arcs
- Switch to **RADIUS mode** to add fillets
- Switch to **CHAMFER mode** for chamfers
- Radii are validated against chord length automatically
- Switch to **SELECT mode** to drag/move to reposition segements or points on the canvas

### 4. Preview
- Stock envelope and profile are shown together
- Selected segment is highlighted
- Background templates (DXF / 3MF) can be displayed for tracing

### 5. Generate Code
- Click **Generate G-code**
- Output is written to `generated_profile.ngc`
- Full program is also shown in the text window

---

## Segment Editor Details

Controls for defining each point on your profile:

- **Z**: Axial position along spindle (negative goes into work)
- **X**: Radial position (diameter value if using G7, radius if using G8)
- **R**: Arc radius at this point (0 = straight line to next point)
- **Corner type**: 
  - `none` = sharp corner
  - `A (fillet)` = rounded corner
  - `C (chamfer)` = angled corner
- **Corner value**: Radius (for fillet) or distance (for chamfer)

**Editor Buttons:**
- **Add**: Add a new segment to the end of profile or after the selected point in the segment list
- **Update**: Modify the selected segment's values
- **Remove**: Delete the selected segment
- **Undo**: Restore the last deleted segment from trash
- **Delete All**: Clear entire profile (you'll be prompted)

**Segment List:**
- Click any segment to select it and load into editor fields
- Drag segments to reorder points in profile sequence
- Press Delete or Backspace key to remove selected segment

---

## Visual Canvas

**What you see:**
- **White background**: Work envelope and machine limits
- **Blue profile**: Your current editable profile geometry
- **Cyan profile** (if imported): Background reference from DXF/STL/3MF
- **Dimensions**: Stock diameter, lengths

**Mouse controls:**
- **Scroll wheel up/down**: Zoom in/out (centers on cursor position)
- **Right-click + drag**: Pan/move the view around
- **Middle-click + drag**: Alternative pan method

**Keyboard:**
- **Click Max canvas**: Expand to fullscreen (fills window)
- **Escape key**: Exit fullscreen, return to normal layout

---

## AXIS Integration

### How It Works

The `add_conversational_menu.py` script (placed in the AXIS integration directory) automatically:
- Adds a "Conversational" menu to the AXIS menu bar
- Registers the Profile Editor as a menu item
- Handles launching profiler.py when selected
- Works across all LinuxCNC configurations without modification

### The Complete Workflow

1. **Launch profiler.py** (standalone or from AXIS menu)
2. **Edit your profile visually** using the segment editor or import geometry
3. **Configure machining parameters** (cycle, tools, speeds, feeds)
4. **Generate G-code** (profiler validates and compiles LinuxCNC-compatible program)
5. **Send to AXIS** (profiler writes `.ngc` file and loads it via `axis-remote`)
6. **Preview/simulate in AXIS** (optional, but recommended before running)
7. **Run on machine** (execute the program in AXIS)

### Configuration

The AXIS integration is customizable via `axis_integration/menusettings.txt`:

```ini
# Path to the profiler script
script=~/linuxcnc/conversational/axis_integration/run_profiler.sh

# Name of the menu item
menu_name=Conversational

# Label for the menu option
menu_label=Profile Editor...
```

Edit this file to customize menu text or point to a different profiler script.

---


---

## Current Limitations & Roadmap

Planned enhancements (not yet implemented):

- Box-select and multi-point transforms
- Numeric constraint editing (lock X or Z)
- Optional metric/imperial toggle (really, who works in imperial?)

These are intentionally deferred to keep the first canvas editor iteration stable and reviewable. But more so because of a lack of time (and it works for me as is)

---

## Credits

**Conversational Profile Editor - profile-editor**

Author: Oscar Wilbers (2026)

---

## Troubleshooting

### profiler.py won't start
- Verify Python 3.9+ is installed: `python3 --version`
- Verify tkinter is available: `python3 -c "import tkinter"`
- Check the terminal for error messages

### AXIS menu doesn't appear
- Verify the INI file points to the correct path for `add_conversational_menu.py`
- Restart AXIS after editing the INI file
- Check `~/.linuxcnc/latest.log` for errors

### DXF import fails
- Install ezdxf: `pip3 install --user ezdxf`
- Verify the file is a valid LWPOLYLINE or POLYLINE

### Missing dependencies on LinuxCNC
- Use `pip3 install --break-system-packages` for newer Debian systems
- Or install via apt where available: `sudo apt install python3-shapely python3-lxml python3-networkx`

---

## Disclaimer & Safety

### Legal Notice

**This software is provided "as-is" without warranty of any kind.** The author (Oscar Wilbers) assumes no liability for:
- Tool breakage or damage
- Workpiece damage or scrap
- Machine damage or malfunction
- Personal injury
- Mental anguish
- Any other losses or damages resulting from the use of this software

You use this tool **entirely at your own risk**.

### Critical Safety Requirements

Before using this tool on any machine:

1. **User Responsibility** – You are responsible for understanding:
   - G-code syntax and semantics
   - Your machine's mechanical capabilities and limits
   - Proper tool setup, speeds, and feeds for your materials
   - LinuxCNC configuration and operation

2. **Validation is Essential** – Always:
   - Run G-code through a simulator (LinuxCNC's preview) first
   - Verify spindle speeds and feed rates are appropriate for your tool and material
   - Check for collisions (stock, chuck, turret, etc.)
   - Run a dry cycle without a workpiece if possible
   - Monitor the first actual cut closely

3. **Machine-Specific Testing** – Different machines have:
   - Different maximum spindle speeds
   - Different feed rate limits
   - Different tool holder clearances
   - Different servo/stepper tuning
   
   What works on one machine may not work on another.

4. **Never Run Unattended** – Always stay at the machine with:
   - Hand on the emergency stop button
   - Ready to halt immediately if anything seems wrong
   - Eyes on the cutting action, not on your phone

5. **Start Conservative** – When in doubt:
   - Use lower speeds and feeds initially
   - Increase gradually while monitoring
   - A broken tool is cheaper than a wrecked machine

### Reporting Issues

If you find bugs or have safety concerns, document them clearly and report them. Do not hide safety issues or ignore warnings.

---
