# SkyReach

## Tagline

A fully printed phone perch that gives your desk some breathing room.

## Inspiration

A laptop, a notebook and a phone can fill a small desk quickly. The phone is useful for instructions or a call, but it often ends up lying flat between everything else. SkyReach explores a simple way to move it beyond the desk edge and keep the screen in view.

A cantilever was a natural starting point for Defying Gravity. The interesting challenge was making the support, clamp and angle adjustment work together using printed parts alone.

## What it does

SkyReach has nine printed pieces. A saddle sits over the desk edge, and a sideways-moving wedge raises a pressure shoe underneath it. A horizontal pin holds the wedge position and can be reached below the tabletop. Twin arms carry a phone cradle with backward viewing angles of 0, 20 and 40 degrees.

The cradle has a backrest, lower lip, side rails and a charging-cable opening. Its pivot and angle pin have separate printed keepers. Each component can be exported and printed individually. The current reference sizes are a 23 mm desk and a 74 x 150 x 9 mm phone.

## How it was built

The geometry was constructed in CadQuery and exported as STEP and STL. PrusaSlicer projects preserve the print orientation and PETG settings for each part. The offline viewer and animated demonstration use the exported model geometry.

The checks cover solid validity, watertight meshes, assembled intersections and 49 sampled movement states. These include placing the saddle on the desk, sliding the wedge, inserting the lock, changing the cradle angle, and removing the phone and fasteners. All 49 samples pass the defined intersection threshold.

## Challenges

The first lock position looked reasonable in the assembled view. Checking its insertion path exposed the problem. The desk occupied the space the pin needed to move through. Moving the lock below the desk and inserting it horizontally cleared that path.

The original angle holes left only about 0.143 mm between neighboring bores. Increasing their spacing brought that to 2.04 mm. Reversing the cradle tilt made the phone lean toward its backrest.

These revisions shaped the final demo. It shows the installation sequence, intended phone seating and print-orientation comparison so a reviewer can inspect the decisions directly.

## Manufacturing decisions

Two frame orientations were sliced with the same PETG profile. On its side, the frame is estimated at 180.68 g and 15 hours 20 minutes. Upright, it is estimated at 192.89 g and 17 hours 5 minutes. Side orientation saves 12.21 g and 1 hour 44 minutes 40 seconds while placing the truss webs in the layer plane.

Both orientations use supports. The orange lines in the demo come from actual support toolpaths. The complete nine-part assembly is estimated at 319.83 g and 29.45 print hours. A separate fit coupon, estimated at 12.48 g, lets a maker inspect pin and bore diameters before committing to the frame.

## What was learned

A clean assembled model can hide an awkward installation step. Checking how the parts get into position changed this design more than adjusting its appearance did. The orientation comparison also gave a concrete reason for the chosen manufacturing setup.

## Current stage and next steps

SkyReach is a CAD and slicer prototype. The animation prescribes movement, and collision checks cover sampled positions. Physical testing is needed to establish grip, clamping preload, pin retention, strength and long-term creep. The horizontal wedge lock has no positive axial keeper. No load rating has been established.

The next step is to print the fit coupon, tune the mating parts and test the assembly with an inert phone-sized dummy. Those measurements are needed before recommending everyday use or expanding the desk and phone sizes.

## Built with

CadQuery, Open CASCADE, Python, trimesh, PrusaSlicer, Three.js, VTK, Playwright and FFmpeg.

## AI assistance

AI assistance was used for CAD development, code, digital checks, documentation and presentation. Editable source and evidence accompany the submission. Entrant names and individual contributions should be entered in the Devpost team fields and must reflect the work each person actually performed.
