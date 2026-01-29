# Conversational Profile Lathe Editor — AXIS Integration Guide

## 1. What is the Conversational Profiler?

The **Conversational Profile Lathe Editor** (`profiler.py`) is a standalone tkinter GUI application that generates LinuxCNC G-code for lathe profile operations (longitudinal roughing/finishing with G71 or facing with G72).

**Key features:**
- Visual profile editing with click-to-draw canvas
- Import/export profiles as DXF files
- Import STL/3MF geometry as background reference
- Full session management (save/restore work)
- Real-time G-code generation and validation
- Direct integration with AXIS for seamless workflow

---

## 2. Installation

### Step 1: Create Conversational Directory Structure

Every LinuxCNC user has a `~/linuxcnc/` directory. Create the conversational folder structure:

```bash
# Create the conversational directory
mkdir -p ~/linuxcnc/conversational

# Copy the required files/directories into it:
# - axis_integration/ (directory containing add_conversational_menu.py and other integration files)
# - profiler.py (the main application)
cp -r /path/to/axis_integration ~/linuxcnc/conversational/
cp /path/to/profiler.py ~/linuxcnc/conversational/
```

**Required structure:**
```
~/linuxcnc/conversational/
    ├── axis_integration/
    │   ├── add_conversational_menu.py
    │   └── ... (other integration files)
    └── profiler.py
```

### Step 2: Verify Python and Dependencies

profiler.py requires **Python 3.9+** with tkinter:

```bash
# Check Python version
python3 --version

# Verify tkinter is available
python3 -c "import tkinter; print('tkinter OK')"
```

**If tkinter is missing:**
- **Ubuntu/Debian:** `sudo apt install python3-tk`
- **Fedora:** `sudo dnf install python3-tkinter`
- **macOS:** Download Python from python.org (includes tkinter)

### Step 3: Make profiler.py Executable (optional but recommended)

```bash
chmod +x ~/linuxcnc/conversational/profiler.py
```

### Step 4: Test Standalone

```bash
cd ~/linuxcnc/conversational
python3 profiler.py
```

You should see the Conversational Profile GUI launch.

---

## 3. Adding Conversational Menu to AXIS

### Add USER_COMMAND_FILE to Your Machine Configuration

Edit your machine's INI file (located in `~/.linuxcnc/configs/YOUR_CONFIG_NAME/`):

```bash
nano ~/.linuxcnc/configs/YOUR_CONFIG_NAME/YOUR_CONFIG_NAME.ini
```

Find the `[FILTER]` section (or create it if it doesn't exist) and add:

```ini
[FILTER]
USER_COMMAND_FILE = ~/linuxcnc/conversational/axis_integration/add_conversational_menu.py
```

**That's it!** When you restart AXIS, you'll see a new "Conversational" menu with an option to launch the Profile Editor.

### How It Works

The `add_conversational_menu.py` script automatically:
- Adds a "Conversational" menu to the AXIS menu bar
- Registers the Profile Editor as a menu item
- Handles launching profiler.py when selected
- Works across all LinuxCNC configurations without modification

### Alternative: Direct Command in Terminal

You can also run profiler.py directly from a terminal while AXIS is running:

```bash
cd ~/linuxcnc/conversational
python3 profiler.py
```

---

## 4. How It Works: The Complete Workflow

### The Design-Generate-Send Pipeline

1. **Launch profiler.py** (standalone or from AXIS menu)
2. **Edit your profile visually** using the segment editor or import geometry
3. **Configure machining parameters** (cycle, tools, speeds, feeds)
4. **Generate G-code** (profiler validates and compiles LinuxCNC-compatible program)
5. **Send to AXIS** (profiler writes `.ngc` file and loads it via `axis-remote`)
6. **Preview/simulate in AXIS** (optional, but recommended before running)
7. **Run on machine** (execute the program in AXIS)

### What Happens When You "Send to LinuxCNC"

```
profiler.py generates G-code
       ↓
Validates against LinuxCNC invariants
       ↓
Writes file: ~/linuxcnc/nc_files/generated_profile_TIMESTAMP.ngc
       ↓
Calls: axis-remote /path/to/file.ngc
       ↓
AXIS loads file in G-code editor window
       ↓
You can preview, simulate, or execute
```

---

## 5. Feature Guide

### 5.1 Visual Profile Editing

**Segment Editor Tab**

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
- **Add**: Add a new segment to the end of profile
- **Update**: Modify the selected segment's values
- **Remove**: Delete the selected segment
- **Undo**: Restore the last deleted segment from trash
- **Delete All**: Clear entire profile (you'll be prompted)

**Segment List:**
- Click any segment to select it and load into editor fields
- Drag segments to reorder points in profile sequence
- Press Delete or Backspace key to remove selected segment

**Workflow example:**
```
1. Enter Z=0, X=4 → Click Add
2. Enter Z=-2, X=4 → Click Add
3. Enter Z=-4, X=2 → Click Add (with optional corner)
4. Enter Z=-4, X=0 → Click Add
5. Canvas shows your profile shape in blue
6. Adjust parameters and click "Generate G-code"
```

### 5.2 Visual Canvas

**What you see:**
- **White background**: Work envelope and machine limits
- **Blue profile**: Your current editable profile geometry
- **Cyan profile** (if imported): Background reference from DXF/STL/3MF
- **Grid lines**: Major and minor reference marks
- **Dimensions**: Stock diameter, lengths, tool positions

**Mouse controls:**
- **Scroll wheel up/down**: Zoom in/out (centers on cursor position)
- **Right-click + drag**: Pan/move the view around
- **Middle-click + drag**: Alternative pan method

**Keyboard:**
- **Double-click on canvas**: Expand to fullscreen (fills window)
- **Escape key**: Exit fullscreen, return to normal layout
- **Ctrl+0** or **View → Reset View**: Fit entire profile in view
- **Ctrl+Plus/Minus**: Zoom in/out by fixed increments

**Canvas is useful for:**
- Verifying profile shape visually before generating code
- Comparing against background geometry (DXF or 3MF import)
- Checking for  obvious errors
- Getting a feel for stock removal and toolpath

### 5.3 Session Management

**What is a session?**

A session saves everything about your current work:
- All profile points and dimensions
- All machining parameters (feeds, speeds, tools, cycles)
- View zoom level and pan position
- Snap grid settings
- Last used fillet/chamfer values

**Autosave:**

profiler automatically saves your work every 30 seconds to:
- **macOS**: `~/Library/Application Support/Conversational Profile/state.json`
- **Linux**: `~/.config/conversational-profile/state.json`

On next launch, you'll be asked: "Restore previous session?" — Click Yes to continue where you left off.

**File Menu:**
- **Open Session...**: Load a saved `.json` file (your own named sessions)
- **Save Session**: Quick save to the currently open session file
- **Save Session As...**: Save under a new name (creates new `.json` file)
- **New Session**: Clear all work and start fresh (will ask for confirmation)

**Best practices:**
- Save important designs with **Save Session As** (e.g., `shoulder_step_v2.json`)
- Use autosave for temporary work
- Create folders to organize: `~/linuxcnc/nc_files/profiles/`

### 5.4 Import/Export DXF

**DXF Import Workflow:**

1. Click **Segments tab → Import tab → DXF sub-tab**
2. Click **"Import DXF"** button
3. Select your `.dxf` file from disk
4. **Configure import options** (see list below)
5. **Preview** updates in real-time on canvas (shown in cyan)
6. Click **"Accept DXF"** to convert to profile segments

**DXF Import Options:**

- **Swap X/Z**: Check if your DXF has axes reversed (e.g., created in CAD with different orientation)
- **Flip Z**: Reverse Z direction (useful if profile is upside-down)
- **Flip X**: Reverse X direction (useful for ID vs OD swaps)
- **Shift min X to 0**: Automatically align leftmost point to spindle centerline
- **Use LINE/ARC**: Preserve arc curves from DXF (unchecked = convert all to lines)
- **DXF X is radius**: If your DXF shows radius values, check this; profiler will double them for diameter mode (G7)
- **Close gaps**: Automatically connect nearby endpoints that are slightly separated
- **Center X on spindle**: Shift entire profile so centerline is at X=0
- **Z offset**: Move entire profile along Z axis (positive = away from chuck)

**DXF Export:**

1. **Create/edit your profile** in the segment editor
2. Click **Segments tab → Import tab → DXF sub-tab**
3. Click **"Export DXF"** button
4. Choose filename and location
5. profiler saves a 2D line drawing (`.dxf` format)

**Use cases for export:**
- Save a record of your design for documentation
- Share the profile with colleagues
- Import into other CAM/CAD software
- Create a reference print for manual verification

### 5.5 Import STL/3MF as Background

**Purpose:** Use a 3D model (STEP file output, part drawing, etc.) as a visual reference while designing your profile

**Workflow:**

1. Click **Segments tab → Import tab → 3MF/STL sub-tab**
2. Click **"Import 3MF"** or **"Import STL"** button
3. Select your 3D model file
4. **Configure placement options:**
   - **Swap axes**: Rotate/reorient model if it's in wrong position
   - **Flip Z / Flip X**: Mirror the model along each axis
   - **Center/align controls**: Position model relative to spindle centerline
   - **Scale**: Shrink or enlarge model (1.0 = original size)
   - **Z offset**: Move along spindle axis
   - **Rotate**: Adjust rotation angle if needed

5. **Preview** shows model as a cyan outline on canvas
6. Click **"Accept"** to set as permanent background reference

**Visual feedback:**
- Your editable profile (blue) overlays the reference geometry (cyan)
- Helps you see how well your profile matches the desired shape
- Useful for validating before sending to machine

**Note:** Background geometry is for reference only—it doesn't get machined. Your editable blue profile is what gets converted to G-code.

### 5.6 Canvas Navigation and View Control

**Zoom:**
- **Scroll wheel** = Zoom in/out (cursor-centered, very intuitive)
- **Mouse over canvas, rotate scroll wheel:**
  - Scroll up = zoom in (closer)
  - Scroll down = zoom out (farther)
  - Zoom centers on where your cursor is pointing

**Pan (move view):**
- **Right-click + drag mouse** = Move view left/right/up/down
- Useful when zoomed in to see different parts of profile

**Fullscreen mode:**
- **Double-click on canvas** = Maximize canvas to fill entire window
- Great for detailed editing on smaller screens
- **Escape key** = Return to normal layout with all controls

**Reset/fit view:**
- **View menu → "Reset View"** or **Ctrl+0** = Zoom/pan to show entire profile
- Useful after zooming in and getting lost

### 5.7 G-code Generation

**What happens:**

When you click "Generate G-code," profiler:
1. Reads all profile points and machining parameters
2. Validates profile (checks for monotonicity, feasible corners, etc.)
3. Generates LinuxCNC-compatible G-code with:
   - Subprogram blocks containing your contour geometry
   - Tool changes with offset compensation (G43)
   - G71/G72 roughing cycles with depth-of-cut passes
   - G70 finishing pass for clean surface
   - Spindle control (M3/M5), feed rates, and retract moves
   - Proper program ending (M30)
4. Validates output G-code against LinuxCNC safety rules
5. Displays result in preview window

**Generated G-code structure:**

```gcode
(Generated by Conversational Profile Lathe Editor)
(Points: Z,X in order)
(Cycle: G71 OD)

G21              (metric)
G18              (lathe mode)
G7               (diameter mode)
M5               (stop spindle)
T1 M6 G43        (tool change + offset)
G97 S1200 M3     (fixed RPM, start clockwise)

o5000 sub        (contour subprogram)
    G1 X4.0000 Z0.0000
    G1 X4.0000 Z-2.0000
    ... more contour moves ...
o5000 endsub

o5001 sub        (wrapper with cycle)
    G0 X52.0000 Z2.0000  (rapid approach)
    G71 Q5000 X52.0 Z2.0 D0.2 I2.0 R1.0 F0.1
    G70 Q5000 F0.05
o5001 endsub

(Main program)
o5001 call       (execute wrapper)
M5               (stop spindle)
G28              (home axes)
M30              (end program)
```

**Common errors:**

| Error | Cause | Fix |
|-------|-------|-----|
| "Z increases" | Profile points not monotonic for G71 | Reorder points so Z values never increase |
| "Missing G43" | Tool offset not applied | Add G43 after tool change (profiler does this automatically) |
| "Fillet too large" | Corner radius doesn't fit between segments | Reduce corner value or increase segment lengths |
| "No tool change" | Only contour, no cycle | Add tool number to parameters |

**Preview window:**

After generation, a text window shows the complete G-code. You can:
- Scroll through the code
- Check for obvious errors
- Copy/paste for reference
- Close when done

### 5.8 Saving G-code to File

**To manually save generated G-code:**

1. **Generate the profile** (see 5.7)
2. Click **"Save as .ngc"** or **"Export G-code"** button
3. Choose location (e.g., `~/linuxcnc/nc_files/my_profile.ngc`)
4. File is saved in LinuxCNC-compatible format
5. You can now:
   - Email or share with colleagues
   - Load it manually into AXIS: File → Open → your_file.ngc
   - Keep an archive for future reference

**File naming tips:**
- Use descriptive names: `shoulder_step_od_v2.ngc` not `profile.ngc`
- Include part number if available: `12345_face_cut.ngc`
- Add version: `hub_profile_rev3.ngc`

### 5.9 Sending G-code to LinuxCNC

**Prerequisites:**
- AXIS must be running: `axis &` or via your startup config
- `axis-remote` command must be available (comes with LinuxCNC)

**Procedure:**

1. **Complete your profile** design in profiler.py
2. **Verify parameters** (tools, speeds, feeds, cycle type)
3. **Click "Send to LinuxCNC"** or **"Send to LinuxCNC and quit"** button
4. profiler automatically:
   - Validates all G-code invariants
   - Writes file: `~/linuxcnc/nc_files/generated_profile_TIMESTAMP.ngc`
   - Calls `axis-remote /path/to/file.ngc`
   - Closes (if you clicked "quit" version)
5. **AXIS window receives the file:**
   - G-code appears in AXIS editor
   - Toolpath is visualized (if tool is defined)
   - Ready to preview or run

**In AXIS after receiving G-code:**

- **File → Edit** = Open full editor (can make adjustments)
- **File → Reload** = Re-read from disk if you've modified it
- **View → Backplot** = Simulate toolpath without running
- **Machine → Run** = Execute on actual machine

**If G-code fails validation:**

profiler shows an error dialog with details:
- "Missing required pattern: G43 must appear after tool change"
- "Hardcoded P100 is forbidden"
- etc.

**Solution:**
1. Note the error message
2. Click OK to close dialog
3. Return to profiler and fix the issue
4. Regenerate and try again

### 5.10 Machining Parameters Reference

**Cycle Type:**
- **G71**: Longitudinal roughing (tool moves parallel to spindle axis, removing material from diameter inward)
- **G72**: Facing roughing (tool moves perpendicular to spindle axis, removing material from end toward chuck)

**Tool Configuration:**
- **Tool # rough**: Primary roughing tool (e.g., 1, 2, 3)
- **Tool # finish**: Separate finish tool (optional, defaults to rough tool if not set)
- If different rough/finish tools:
  - profiler generates two tool-change sequences
  - First: rough tool makes G71/G72 passes
  - Second: finish tool makes G70 light pass
  - Example output: `T1 o100 call` then `T2 o101 call`

**Speed and Feeds:**
- **Spindle RPM**: Fixed rotation speed (G97 mode, fixed RPM)
- **Feed rough**: Feed rate during G71/G72 passes (e.g., 0.1 mm/rev)
- **Feed finish**: Feed rate during G70 finish pass (e.g., 0.05 mm/rev)
- **Feed mode**:
  - **G95**: Per revolution (default, varies with RPM)
  - **G94**: Per minute (fixed linear speed regardless of RPM)

**Depth Control:**
- **DOC (I)**: Depth of cut per pass in X direction (e.g., 2.0 mm means remove 2mm radius per pass)
- **Retract (R)**: Distance tool retracts along Z between passes (e.g., 1.0 mm) to clear chips
- **Stock allowance (D)**: Amount of material left for G70 finish pass (e.g., 0.2 mm) — not removed by roughing

**Stock and Clearance:**
- **Stock diameter**: Initial workpiece diameter (OD)
- **Stock length**: Length along Z axis
- **Safe clearance X**: Distance tool must pull away in X before rapid moves (e.g., 2 mm)
- **Safe clearance Z**: Distance tool must pull away in Z before rapid moves
- **G7 diameter mode**: If checked, all X values are in diameter (usual). If unchecked, X is radius.

**Optional Cycle Entry:**
- **Start X** (optional): Override automatic cycle entry point in X
- **Start Z** (optional): Override automatic cycle entry point in Z
- Leave both at 0 to let profiler calculate automatically

---

## 6. Architecture: Why `axis-remote` and Not stdout Filters?

### The Problem with Stdout Filters (Historical)

Earlier versions tried to use profiler.py as an **AXIS filter** in `axis.ini`:

```ini
FILTER = /path/to/profiler.py
```

This would configure profiler to write G-code to stdout, which AXIS would consume. **This is dangerous:**

1. AXIS **re-executes** profiler.py instead of just running the generated G-code
2. Python errors appear in the CNC controller (machine safety issue)
3. If profiler re-reads state, infinite loops occur
4. Machine behavior becomes unpredictable
5. Operator can't see the actual G-code being sent
6. No opportunity to simulate before running

### The Solution: axis-remote

Modern versions generate a **real `.ngc` file** and load it properly:

```python
out_path = Path.home() / "linuxcnc" / "nc_files" / f"generated_profile_{ts}.ngc"
out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(gcode, encoding="ascii")
subprocess.run(["axis-remote", str(out_path)], check=False)
```

**Why this is better:**
- ✅ Generates a **persistent, inspectable G-code file**
- ✅ AXIS loads the **G-code file**, not the Python script
- ✅ AXIS displays code in its native editor (fully editable)
- ✅ No Python interpreter runs during machine execution
- ✅ Clear separation of concerns: Python generates, G-code executes
- ✅ Operator sees exactly what will run before running it

### How axis-remote Works

`axis-remote` is a LinuxCNC utility that:
1. Accepts a `.ngc` file path: `axis-remote /path/to/file.ngc`
2. Communicates with running AXIS GUI via Unix socket
3. Tells AXIS: "Load and preview this file"
4. AXIS receives the file path and loads it in its G-code editor
5. Operator can preview (backplot), simulate, or run

This is **safe, transparent, and standard** in modern LinuxCNC workflows.

---

## 7. Troubleshooting

### profiler.py Won't Launch

**Error: `ModuleNotFoundError: No module named 'tkinter'`**

tkinter is not installed. Install it:
```bash
# Ubuntu/Debian
sudo apt install python3-tk

# Fedora
sudo dnf install python3-tkinter

# macOS
# Download Python from python.org (includes tkinter)
```

Then retry: `python3 profiler.py`

**Error: `No such file or directory: profiler.py`**

File is not where you think it is:
```bash
# Verify location
ls -la ~/.linuxcnc/configs/YOUR_CONFIG/conversational/profiler.py

# Check permissions
chmod +x ~/.linuxcnc/configs/YOUR_CONFIG/conversational/profiler.py

# Try with full path
python3 ~/.linuxcnc/configs/YOUR_CONFIG/conversational/profiler.py
```

### G-code Won't Send to AXIS

**Error: `axis-remote: command not found`**

LinuxCNC not installed or `axis-remote` not in your PATH:
```bash
# Check if axis-remote exists
which axis-remote

# If not found, install/reinstall LinuxCNC
sudo apt install linuxcnc     # Ubuntu/Debian
sudo dnf install linuxcnc     # Fedora
```

**Error: `Connection refused` when sending to AXIS**

AXIS is not running:
```bash
# Start AXIS
axis &

# Or start via your config
linuxcnc ~/.linuxcnc/configs/YOUR_CONFIG/YOUR_CONFIG.ini
```

Then try sending again from profiler.

**G-code loads in AXIS but won't preview or simulate**

Check AXIS status bar for errors:
- "Tool not defined" = Add tool definitions to your tool table
- "Invalid G-code" = Review the generated G-code for syntax errors
- "Collision detected" = Adjust tool positions or profile geometry

**Possible fixes:**
- Regenerate G-code with corrected parameters
- Check tool table in AXIS: Tools → Edit Tool Table
- Verify machine configuration limits

### Visual Editor Issues

**Canvas is blank or frozen**

Try:
```
View → Reset View (or Ctrl+0)     # Fit profile in view
Zoom in/out with scroll wheel     # See if geometry appears
Right-click + drag to pan         # Look around canvas
```

If still blank:
- Segment list might be empty (no points added yet)
- Click "Add" to create your first point
- Or import a DXF file

**Zoom is too fast or too slow**

Scroll speed depends on system settings. Workaround:
- Use **View** menu zoom buttons instead of scroll wheel
- Or hold **Ctrl** while scrolling to adjust sensitivity

**Session won't load**

Corrupted `.json` file:
```bash
# Check file exists
cat ~/.config/conversational-profile/state.json

# If it's empty or corrupt, delete it
rm ~/.config/conversational-profile/state.json
# profiler will create a fresh one on next launch
```

---

## 8. Summary

The Conversational Profile Lathe Editor provides a **complete, integrated workflow:**

1. **Design**: Visual editing with import/export (DXF, STL, 3MF)
2. **Save**: Full session management for design iteration
3. **Generate**: Real-time G-code with LinuxCNC validation
4. **Send**: Direct AXIS integration via `axis-remote`
5. **Execute**: Machine-ready code with preview and simulation

**Design philosophy:**
- **Separation of concerns**: Python generates, AXIS visualizes, G-code executes
- **Transparency**: Operator always sees actual G-code before running
- **Safety**: Real files, no filters, standard LinuxCNC workflow
- **Convenience**: One-click integration from profiler to machine

For additional help, review the generated `.ngc` files (they're human-readable) and consult your machine's G-code documentation.
