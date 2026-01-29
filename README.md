# Conversational Profile (PyNGCGUI-friendly)

A lightweight Tk-based conversational editor for lathe profiles, designed for **LinuxCNC / PathPilot** style workflows.

It lets you **sketch, edit, and preview turning profiles interactively**, then generates a correct **G71 or G72 roughing cycle with a G70 finish pass**.  
All core functionality uses only the Python standard library (Tk), so it can be dropped directly into a PyNGCGUI environment.

Optional DXF / 3MF import is supported via external libraries.

---

## Design goals

This tool is intentionally **not** a full CAD/CAM system. The goals are:

- Fast, direct profile creation for **turning**
- A **canvas-first workflow** (draw and adjust visually, not by typing coordinates)
- Safe output for LinuxCNC canned cycles (monotonic Z, valid arcs)
- Minimal dependencies, suitable for machine-side use
- Clear separation between **editor/UI** and **G-code generation**

---

## Key features

### Profile editing
- Interactive canvas-based editor
- Add points by clicking in **LINES mode**
- Fillets (C) and chamfers (A) applied per-corner
- Optional arc segments using radius (R)
- Segment list with live synchronization to the canvas
- Clean-slate delete: start from an empty profile at any time

### Drawing aids
- Shift modifier for **angle constraint** (0° / 45° / 90°)
- Optional snap-to-grid (configurable step size)
- Rubber-band preview while drawing
- Clear mode indicator and cursor feedback

### Navigation
- Pan by dragging
- Mouse-wheel zoom **about cursor** (anchor-preserving)
- Stable stock envelope prevents jumpy zooming
- Fixed stock length for predictable view bounds

### Import & tracing
- DXF import (LWPOLYLINE / POLYLINE, optional LINE/ARC stitching)
- 3MF / STL outline projection via trimesh
- Imported outlines can be:
  - Applied as editable profile points, or
  - Used as a **background template** for manual tracing

### Output
- Generates:
  - G71 (longitudinal) or G72 (facing) roughing
  - G70 finish pass
- Supports OD / ID, G7 (diameter) or G8 (radius)
- Automatic validation to prevent:
  - Non-monotonic Z paths
  - Invalid arc radii
- Generator logic lives in `ProfileGenerator` for reuse

---

## Run

```bash
cd conversational
python3 profiler.py
```

Optional: enable DXF import (reads first LWPOLYLINE / POLYLINE):
```bash
python3 -m pip install --user ezdxf
```

---

## Installation on Debian with LinuxCNC

LinuxCNC typically uses the system Python. On newer Debian versions (12+), pip is restricted to prevent conflicts with system packages.

### 1. Install via apt (preferred when available)

```bash
sudo apt update
sudo apt install python3-shapely python3-lxml python3-networkx
```

### 2. Install packages not in apt repositories (ezdxf, trimesh)

On newer Debian, even `--user` may be blocked. On a **dedicated LinuxCNC machine**, use:

```bash
pip3 install --break-system-packages ezdxf trimesh
```

This is safe as long as you do not overwrite apt-managed packages.

### Verify installation

```bash
python3 -c "import ezdxf, trimesh, shapely; print('All modules installed')"
```

**Notes:**
- DXF import → `ezdxf`
- 3MF import → `trimesh`, `networkx`, `lxml`
- Non-convex outline extraction → `shapely`

---

## Usage overview

### 1. Set stock and cycle parameters
- Stock diameter and length
- Safe clearances
- G71 (OD/ID turning) or G72 (facing)
- DOC, retract, finish allowance, feeds, spindle

### 2. Create the profile
- optionally import dxf, stl or 3MF to use as background image
- Use **LINES mode** to click points directly on the canvas
- Z is enforced monotonic (required for LinuxCNC canned cycles)
- Hold **Shift** to constrain angles (horizontal / vertical / 45°)
- Optional snap-to-grid for precise placement

### 3. Add corners and arcs
- Switch to **RADIUS** mode to add fillets
- Switch to **CHAMFER** mode for chamfers
- Radii are validated against chord length automatically

### 4. Preview
- Stock envelope and profile are shown together
- Selected segment is highlighted
- Background templates (DXF / 3MF) can be displayed for tracing

### 5. Generate code
- Click **Generate G-code**
- Output is written to `generated_profile.ngc`
- Full program is also shown in the text window

---

## Reuse in PyNGCGUI

The G-code logic is completely separated from the UI:

```python
gen = ProfileGenerator(params)
gcode = gen.generate(points)
```

This allows easy reuse inside a PyNGCGUI panel:
- Collect points and parameters in your UI
- Call `generate()`
- Write to a temporary `.ngc`
- Load and run via LinuxCNC

---

## Current limitations / roadmap

Planned enhancements (not yet implemented):

- Select mode (move points and segments directly)
- Segment splitting by clicking near a line
- Box-select and multi-point transforms
- Numeric constraint editing (lock X or Z)
- Optional metric/imperial toggle

These are intentionally deferred to keep the first canvas editor iteration stable and reviewable.
