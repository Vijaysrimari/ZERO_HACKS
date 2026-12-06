# SkyReach

A fully printed phone perch that gives your desk some breathing room.

SkyReach suspends a phone beyond a desk edge using a saddle, transverse wedge, pressure shoe and indexed cradle. The current prototype uses a 23 mm desk and a 74 x 150 x 9 mm phone. Cradle positions lean backward at 0, 20 and 40 degrees.

## Open the project

Extract the complete ZIP first. Open deliverables/SkyReach_viewer.html in Chrome or Edge to orbit, explode and download the assembly. Open deliverables/SkyReach_simulation.html to play or scrub the engineering demonstration. Both work offline.

The primary narrated video is deliverables/SkyReach_walkthrough.mp4, lasting 58 seconds. SkyReach_usage_narrated.mp4 shows a stylized person using the intended workspace arrangement with narration.

Editable construction is in src/build.py. CAD exports are in deliverables/models, printing STLs in deliverables/print_parts and slicer projects in deliverables/slicer. Start with submission/SUBMISSION_CHECKLIST.md for official requirements and the upload procedure. DEVPOST_DRAFT.md contains the project story.

## Assembly

1. Remove supports and inspect bores. Use the optional fit coupon to inspect diameter fits.
2. Preassemble the cradle using its pivot, index pin and downward keepers. Leave the phone out.
3. Place wedge and shoe in the saddle. Withdraw the horizontal lock. The demonstration starts with the wedge 16 mm toward positive Y and the shoe 1.6 mm below nominal contact.
4. Slide the saddle over the reference desk and advance the wedge toward contact.
5. Insert the lock horizontally below the desk. Establish grip and retention with an inert dummy before placing a phone.
6. To change tilt, remove the phone, support the cradle, remove the index keeper and pin, reposition, then reinsert both.
7. Remove the horizontal lock and reverse the wedge to release.

## Evidence and limits

| Review question | Evidence |
| --- | --- |
| Can the parts fit together and move through the demonstrated sequence? | evidence/geometry_report.json, motion_report.json and adjustment_report.json under deliverables |
| Why print the frame on its side? | deliverables/orientation/comparison.json and the two slicer projects |
| Can the CAD be edited and regenerated? | src/build.py and the rebuild commands below |
| Are media and model exports valid? | deliverables/evidence/final_audit_report.json |
| Does the archive match the reviewed files? | submission/SHA256.json |

Nine valid single watertight solids pass nominal assembled interference checks. There are 49 sampled movement states using a 0.05 mm3 intersection threshold and a 400 x 600 x 23 mm reference desk. The angle-hole ligament is 2.04 mm.

The checks cover sampled rigid-body clearance. Grip, clamping preload, axial lock retention, strength, creep and usability require physical tests. The horizontal wedge pin has no positive axial keeper. The pivot and index keepers are gravity seated. The shoe reaches nominal contact with no calculated preload. No load rating is established.

The demo uses a labeled cutaway and transparent frame/wedge surfaces to reveal the shoe. Collision checks use the full desk. Unsupported-print risks are predictions. Both supported orientations sliced successfully.

## Manufacturing

The evaluation profile is PETG, 0.4 mm nozzle, 0.2 mm layers, five walls, 35% gyroid and supports. Re-slice for the actual printer and filament. The nine-part assembly estimates 319.83 g, 29.45 print hours and USD 7.99 of filament at USD 25/kg. Coupon, electricity, labor and failed prints are excluded.

The frame on its side estimates 180.68 g and 15 h 20 min 16 s. Upright estimates 192.89 g and 17 h 4 min 56 s. Side printing saves 12.21 g and 1 h 44 min 40 s. The fit coupon estimates 12.48 g and 1 h 36 min 20 s. Its bores print vertically; horizontal assembly bores still need inspection.

## Rebuild

Install requirements.txt in a Python virtual environment. Place the official portable PrusaSlicer under tools/prusaslicer. Rendering uses Chrome at the configured path and narration uses Windows SAPI. The archive omits the environment and portable slicer application.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/build.py
.\.venv\Scripts\python.exe src/verify_motion.py
.\.venv\Scripts\python.exe src/verify_adjustment.py
.\.venv\Scripts\python.exe src/slice.py
.\.venv\Scripts\python.exe src/finalize_projects.py
.\.venv\Scripts\python.exe src/compare_orientations.py
.\.venv\Scripts\python.exe src/fit_coupon.py
.\.venv\Scripts\python.exe src/build_viewer.py
.\.venv\Scripts\python.exe src/studio.py
.\.venv\Scripts\python.exe src/usage_video.py
.\.venv\Scripts\python.exe src/final_audit.py
.\.venv\Scripts\python.exe src/package.py
```

## Authorship and submission

AI assistance contributed to CAD development, code, checks, documentation and presentation. Add actual entrants and contributions in Devpost. Acceptance of the custom construction-tree screenshot is unconfirmed. Eligibility and build-window compliance require entrant confirmation. The submission guide includes sources and a draft organizer question.
