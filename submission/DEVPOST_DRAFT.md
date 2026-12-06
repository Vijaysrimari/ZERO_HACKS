# SkyReach — Bring your screen within reach

## Inspiration
A phone can take up valuable room on a crowded study desk or workbench. SkyReach explores a locally printable perch that suspends the phone beyond the desk edge while keeping instructions or a call in view.

## What it does
Nine printed pieces form a cantilever frame, transverse wedge clamp and cradle. A horizontal locking pin is accessible below the desk. The cradle leans backward at 0°, 20° or 40°, with a backrest, bottom lip and side rails. The design uses printed geometry without metal fasteners, tape or glue.

## How we built it
We authored the model in CadQuery and exported STEP and STL. We checked valid solids, watertight meshes, assembled interference and 25 sampled motion states. Real PrusaSlicer toolpaths supply the orange support lines in the real-time demo.

## Engineering revisions
Review exposed an obstructed vertical lock insertion path and a 0.143 mm ligament between angle holes. We moved the lock below the desk with horizontal insertion, widened hole spacing to a 2.04 mm ligament, and reversed the tilt so gravity directs the phone toward its backrest. The installation and tilt sequences use the revised geometry.

## Manufacturing decisions
With identical PETG settings, the frame on its side estimates 180.68 g and 15 h 20 min 16 s. Upright estimates 192.89 g and 17 h 4 min 56 s. Side printing saves 12.21 g and 1 h 44 min 40 s and aligns the truss webs with the layers. Both configurations use supports. Unsupported sagging and poor fit are predicted risks that require physical confirmation.

## What the simulation establishes
The demo answers installation, phone seating and print orientation questions. All 25 sampled motion states pass the defined intersection threshold. Nine parts are valid solids. This is a rigid-body CAD and slicer prototype for one reference desk and phone. Grip, preload, axial lock retention, strength and long-term creep remain unmeasured. No payload rating or accessibility validation is claimed.

## Next steps
Print and tune mating fits, measure grip and deflection with an inert phone dummy, and evaluate assembly with intended users.

## Built with
CadQuery, Python, Open CASCADE, trimesh, PrusaSlicer, Three.js, Playwright and FFmpeg. AI assisted the design, analysis, documentation and presentation. Add actual entrant names, roles and contributions before publishing.
