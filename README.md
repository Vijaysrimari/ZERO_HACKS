# SkyReach

SkyReach is an all-printed desk-edge phone perch for a nominal 23 mm desk and a 74 Ãƒâ€” 150 Ãƒâ€” 9 mm phone. A transverse wedge raises a pressure shoe. A horizontal printed pin locks the wedge below the tabletop. The cradle indexes backward through 0Ã‚Â°, 20Ã‚Â° and 40Ã‚Â°.

Open **deliverables/SkyReach_simulation.html** for the real-time demonstration, with pause and scrub controls. **deliverables/SkyReach_walkthrough.mp4** is the narrated submission video. Both show the exported CAD meshes and actual slicer support toolpaths. The separate SkyReach_viewer.html supports orbiting, exploded inspection and STEP download.

## Installation

1. Clean support material and inspect every bore. Check printed fit before assembly.
2. Preassemble the cradle on the frame with its pivot, index pin and downward keepers. Leave the phone out.
3. Place the wedge and shoe in the saddle. Withdraw the horizontal wedge lock. Start with the wedge 16 mm toward positive Y and the shoe 1.6 mm below its final position.
4. Slide the saddle over the desk edge. Advance the wedge toward its nominal contact position.
5. Insert the horizontal pin from the back of the saddle, below the desk. Check actual grip and pin retention with an inert dummy before using a phone.
6. To change tilt, remove the phone, support the cradle, remove the index keeper and pin, reposition, then reinsert both. The phone leans backward into its backrest. The lower lip and side rails locate it.
7. Withdraw the wedge lock and reverse the wedge to release.

## Fit coupon

The optional fit coupon in deliverables/fit_coupon checks four pin/bore diameter pairs before printing the frame. Its slicer estimate is 12.48 g and 1 h 36 min 20 s. See its README for the limits of this fit check.

## Digital evidence

Nine valid single watertight solids pass nominal pairwise interference checks. The motion report evaluates 25 sampled states for installation, wedge travel, lock insertion and cradle rotation. An additional 24 sampled states check phone and fastener removal at all three indexed angles. The angle-hole ligament is 2.04 mm. Samples use a 0.05 mmÃ‚Â³ intersection threshold and cover a 400 Ãƒâ€” 600 Ãƒâ€” 23 mm desk.

The rigid-body demonstration prescribes the motion. The checks establish sampled clearance and intended geometric seating. Clamping force, friction, axial lock retention, material strength, creep, fatigue and accessibility need physical measurements. The horizontal lock has no positive axial keeper. Do not use this prototype for vibration or overhead mounting. The nominal shoe position provides contact with no calculated preload.

Frame orientation comparison uses the same PETG profile. Side orientation estimates 180.68 g and 15 h 20 min 16 s. Upright estimates 192.89 g and 17 h 4 min 56 s. Side orientation saves 12.21 g and 1 h 44 min 40 s and places truss webs in the layer plane. Both use supports. The video briefly hides supports to explain a predicted sagging/fit risk. No physical orientation failure or strength superiority was measured.

## Rebuild

Use the pinned requirements and official PrusaSlicer portable executable under tools/prusaslicer. Chrome at the path in the capture script and Windows SAPI supply rendering and narration.

```powershell
.\.venv\Scripts\python.exe src/build.py
.\.venv\Scripts\python.exe src/verify_motion.py
.\.venv\Scripts\python.exe src/verify_adjustment.py
.\.venv\Scripts\python.exe src/slice.py
.\.venv\Scripts\python.exe src/finalize_projects.py
.\.venv\Scripts\python.exe src/compare_orientations.py
.\.venv\Scripts\python.exe src/fit_coupon.py
.\.venv\Scripts\python.exe src/build_viewer.py
.\.venv\Scripts\python.exe src/studio.py
.\.venv\Scripts\python.exe src/package.py
```

The evaluation profile uses PETG, a 0.4 mm nozzle, 0.2 mm layers, five walls, 35% gyroid and supports. Re-slice for the actual printer. Supplied G-code is evaluation output.

## Submission evidence

The editable construction source is src/build.py. The displayed construction tree contains recorded CadQuery operations. Organizer acceptance of this code-based construction screenshot remains unresolved. The source and actual work history must be provided accurately, including AI assistance and entrant contributions.

Official brief https://zero-g-hacks.devpost.com/updates/48108-zero-g-hacks-has-begun-official-secret-theme-reveal-defying-gravity

The demo uses a labeled cutaway during wedge travel. The frame and wedge become transparent to reveal the pressure shoe. Desk dimensions and collision checks use the full desk geometry.
