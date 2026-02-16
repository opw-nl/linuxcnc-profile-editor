# Example Workflow: Creating a Profile from STL

This tutorial demonstrates the complete workflow for creating a lathe profile using the Gardena adapter STL as a reference.

---

## Overview

We'll create a turned profile by:
1. Importing the STL as a background reference
2. Tracing the rotational outline with profile points
3. Adding chamfers and radii for finishing details
4. Adjusting geometry for optimal cutting
5. Setting machining parameters
6. Generating G-code
7. Sending to LinuxCNC/AXIS

**Time estimate:** 10-15 minutes

---

## Step 1: Import the STL File

1. Launch the profiler:
   ```bash
   cd ~/linuxcnc/conversational
   python3 profiler.py
   ```

2. Click **Import 3MF/STL** button
3. Navigate to `examples/gardena-adapter-g33249x2309-v0.stl`
4. Select the file and click **Open**

**Result:** The STL will be loaded and analyzed for rotational profile extraction.

![Main window after loading, showing the import dialog](Images/3_intro.jpg)

---

## Step 2: Use as Background Template

1. In the import dialog that appears, select **"Use as background template"**
2. The outline will be displayed in cyan on the canvas
3. Close the dialog

**Why use as background?**
- Allows manual tracing with full control
- Better for complex shapes that need simplification
- Lets you decide which features to include/exclude

![Canvas showing cyan background outline with grid](Images/4_intro.jpg)

---

## Step 3: Trace the Profile with Points

Switch to **LINES mode** and click to add points along the profile:

1. Start at Z=0 (face of the part)
2. Click along the major diameter changes
3. Work from right to left (Z decreases, going into the work)
4. Follow the cyan outline as a guide

**Example point sequence for Gardena adapter:**
- Point 1: Z=0, X=26 (starting face, outer diameter)
- Point 2: Z=-5, X=26 (cylindrical section)
- Point 3: Z=-8, X=24 (step down)
- Point 4: Z=-15, X=24 (main body)
- Point 5: Z=-18, X=22 (taper start)
- Point 6: Z=-22, X=20 (thread diameter)
- Point 7: Z=-25, X=0 (center, end of profile)
  
**Tips:**
- Hold **Shift** to constrain to horizontal/vertical
- Use **snap-to-grid** for precision
- Fewer points = smoother cuts (add only essential features)

![Canvas with blue profile points overlaid on cyan background](Images/5_intro.jpg)

---

## Step 4: Add curves, Chamfers and Radii

Refine corners for better finishing:

### Adding a Chamfer (Sharp Corner)

1. Select a segment in the list where you want a chamfer
2. Switch to **CHAMFER mode**
3. Set corner type to `C` (chamfer)
4. Enter chamfer distance (e.g., 0.5mm)
5. Click **Update**

**Common locations:**
- External corners where tool entry/exit occurs
- Sharp steps that don't need to be perfectly square

### Adding a Radius Fillet

1. Select the segment
2. Switch to **RADIUS mode**
3. Set corner type to `A` (arc/fillet)
4. Enter radius value (e.g., 1.0mm)
5. Click **Update**

**Common locations:**
- Internal corners that need to be rounded
- Transitions between diameters
- Functional radii (e.g., O-ring grooves)

![Segment editor showing chamfer/radius settings](Images/12_intro.jpg)

---

## Step 5: Adding arc Segments

Use arc segments when you want a smooth arc between two points:

1. Switch draw mode to **SELECT**
2. Click the segment you want to have a arc
3. Enter the radius value when prompted
4. The segment will appear in the list with an **R** value

**Tip:** If the radius is too small for the chord length, it will be auto-corrected to the minimum valid radius.

![Adding a radius segment](Images/9_intro.jpg)

---

## Step 6: Adjust Points and Segments

Fine-tune the profile:

### Moving Points
1. Select a segment in the list
2. Edit Z or X values in the fields
3. Click **Update** to apply changes
4. Watch the canvas update in real-time

### Reordering Segments
1. Drag segments up/down in the list to change cut order
2. Profile updates automatically

### Removing Segments
1. Select unwanted segment
2. Press **Delete** key or click **Remove**
3. Use **Undo** if you remove by mistake

**Validation:**
- Check that Z values are monotonic (decreasing or staying same)
- Verify arcs don't exceed chord length limits
- Ensure profile stays within stock envelope

![Canvas with adjusted profile, showing final geometry](Images/6_intro.jpg)

---

## Step 7: Set Machining Parameters

Configure the cutting cycle:

### Stock Settings
- **Stock Diameter:** 30mm (larger than max profile diameter)
- **Stock Length:** 30mm (longer than profile Z span)
- **Starting Z:** 5mm (safe clearance from part face)

### Cycle Selection
- **Cycle type:** G71 (longitudinal roughing for OD)
- **Operation:** OD (outside diameter turning)
- **Radius/Diameter mode:** G7 (diameter programming)

### Tool & Feeds
- **Depth of Cut (DOC):** 1.5mm (conservative for roughing)
- **Retract distance:** 1mm (clearance between passes)
- **Finish allowance:** 0.2mm (material left for finish pass)
- **Roughing feed:** 150mm/min
- **Finishing feed:** 80mm/min
- **Spindle speed:** 1200 RPM

### Safe Clearances
- **X clearance:** 2mm (radial safe distance)
- **Z clearance:** 2mm (axial safe distance)

![Parameters panel with values filled in](Images/19_intro.jpg)

---

## Step 8: Generate G-code

1. Click **Generate G-code** button
2. Review the generated program in the text window
3. Check for:
   - Proper G71/G70 cycle calls
   - Correct start point (safe above stock)
   - Profile block matches your geometry
   - Tool changes if applicable

**Output file:** `generated_profile.ngc` in the working directory

**What to look for:**
```gcode
(Stock diameter: 30mm, length: 30mm)
G7 (diameter mode)
G71 P10 Q20 U0.2 W0.1 D1.5 F150 S1200
N10 G0 X26 Z0
G1 X26 Z-5
...
N20 G0 X0 Z0
G70 P10 Q20 F80
```

![G-code output window showing generated program](Images/20_intro.jpg)

---

## Step 9: Send to LinuxCNC

### Option A: Direct Send (AXIS Running)

1. Ensure AXIS is running
2. Click **Send to LinuxCNC** button
3. File is automatically loaded into AXIS G-code editor

### Option B: Manual Load

1. Copy `generated_profile.ngc` to `~/linuxcnc/nc_files/`
2. Open AXIS
3. Use File → Open to load the program

### Before Running on the Machine

**CRITICAL SAFETY CHECKS:**

1. **Simulate first**
   - Use AXIS preview/backplot
   - Verify tool paths are correct
   - Check for collisions (stock, chuck, turret)

2. **Verify parameters**
   - Spindle speed appropriate for material
   - Feed rates safe for your machine
   - Tool is correctly setup and measured

3. **Dry run**
   - Run with spindle off (if possible)
   - Or run with rapid override reduced
   - Watch the first pass very carefully

4. **First cut monitoring**
   - Hand on E-stop
   - Watch chip formation
   - Listen for unusual sounds
   - Be ready to halt immediately

![AXIS preview showing toolpath](Images/14_intro.jpg)

In this case, there is too much meat above the profile. Simple open the editor again. Let it open the previous session and all settings are restored from the previous setting. Now adjust the stock size to match the actual stock (maybe add a mm or 2 for 'dry testing')

![AXIS preview showing toolpath](Images/16_intro.jpg)

Send the file to linuxcnc again... 

![AXIS preview showing corrected toolpath](Images/18_intro.jpg)

## Expected Results

**After successful execution:**
- Clean roughing passes at 1.5mm DOC
- 0.2mm finish allowance left on profile
- Final finish pass at 80mm/min
- Profile matches your traced geometry

**Part features:**
- Major diameters within tolerance
- Chamfers and radii as specified
- Good surface finish from finish pass
- No tool marks or chatter

---

## Troubleshooting

### Profile won't generate
- Check Z values are monotonic (no reversals)
- Verify arc radii don't exceed chord length
- Ensure profile stays within stock envelope

### Collisions in simulation
- Increase stock diameter
- Adjust X/Z clearances
- Check tool nose radius compensation

### Poor surface finish
- Reduce finishing feed rate
- Check spindle speed for material
- Verify tool is sharp and properly mounted

### Tool breakage risk
- Reduce DOC (start at 0.5mm for testing)
- Slow feed rates
- Check material hardness

---

## Next Steps

- Save your session for future reference
- Export profile as DXF for documentation
- Create variations by adjusting parameters
- Try internal diameter (ID) profiles with G71

---

## Tips for Success

1. **Start simple** - Trace basic geometry first, add details later
2. **Use fewer points** - LinuxCNC interpolates smoothly
3. **Test parameters** - Run air cuts before live material
4. **Keep backups** - Save working profiles before major changes
5. **Document settings** - Note what works for different materials

Happy turning! 🔧
