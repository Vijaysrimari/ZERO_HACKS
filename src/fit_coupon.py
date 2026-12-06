"""Print a small bore and pin sample before committing to the frame."""

from pathlib import Path
import cadquery as cq
import subprocess, json, re, zipfile

R = Path(__file__).resolve().parents[1]
out = R / "deliverables/fit_coupon"
out.mkdir(exist_ok=True)
plate = cq.Workplane("XY").box(80, 18, 8, centered=False)
pieces = []
for x, hole, shaft, head in [
    (12, 8.6, 7.9, 14),
    (32, 5.6, 4.9, 12),
    (52, 4.6, 3.9, 6),
    (70, 3.3, 2.7, 6),
]:
    plate = plate.cut(
        cq.Workplane("XY", origin=(x, 9, -1)).circle(hole / 2).extrude(10)
    )
    pin = cq.Workplane("XY", origin=(x, 32, 0)).circle(shaft / 2).extrude(12)
    pin = pin.union(cq.Workplane("XY", origin=(x, 32, 0)).circle(head / 2).extrude(2.4))
    pieces.append(pin.val())
pieces.append(plate.val())
compound = cq.Compound.makeCompound(pieces)
for extension in ["step", "stl"]:
    cq.exporters.export(compound, str(out / ("fit_coupon." + extension)))
exe = next((R / "tools/prusaslicer").rglob("prusa-slicer-console.exe"))
for action, extension in [("--export-3mf", "3mf"), ("--export-gcode", "gcode")]:
    subprocess.run(
        [
            str(exe),
            str(out / "fit_coupon.stl"),
            "--load",
            str(R / "manufacturing/skyreach.ini"),
            "--center",
            "125,105",
            action,
            "--output",
            str(out / ("fit_coupon." + extension)),
        ],
        check=True,
        capture_output=True,
    )
text = (out / "fit_coupon.gcode").read_text()
config = text.split("; prusaslicer_config = begin", 1)[1].split(
    "; prusaslicer_config = end", 1
)[0]
with zipfile.ZipFile(out / "fit_coupon.3mf") as z:
    entries = {n: z.read(n) for n in z.namelist()}
entries["Metadata/Slic3r_PE.config"] = config.encode()
with zipfile.ZipFile(out / "fit_coupon.3mf", "w", zipfile.ZIP_DEFLATED) as z:
    for name, data in entries.items():
        z.writestr(name, data)
stats = {
    key: re.search("; " + re.escape(key) + " = (.+)", text).group(1)
    for key in ["filament used [g]", "estimated printing time (normal mode)"]
}
(out / "estimates.json").write_text(json.dumps(stats, indent=2))
(out / "README.txt").write_text(
    "Print this coupon using the production material and settings. Left to right, the bores are 8.6, 5.6, 4.6 and 3.3 mm. Corresponding loose test pins are 7.9, 4.9, 3.9 and 2.7 mm in shaft diameter. Check sliding fit after cleanup. The coupon checks diameter fit in this orientation. Assembly bores may print horizontally and require separate inspection. This does not qualify load capacity or clamp grip."
)
print(stats)
