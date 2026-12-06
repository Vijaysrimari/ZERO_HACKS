"""Slice identical frame geometry in two orientations with the same profile."""

from pathlib import Path
import json, re, subprocess, zipfile
import trimesh

R = Path(__file__).resolve().parents[1]
D = R / "deliverables"
out = D / "orientation"
out.mkdir(exist_ok=True)
exe = next((R / "tools/prusaslicer").rglob("prusa-slicer-console.exe"))
mesh = trimesh.load(D / "models/01_frame.stl")
mesh.apply_translation(-mesh.bounds[0])
mesh.export(out / "frame_upright.stl")
for action, suffix in [("--export-3mf", ".3mf"), ("--export-gcode", ".gcode")]:
    run = subprocess.run(
        [
            str(exe),
            str(out / "frame_upright.stl"),
            "--load",
            str(R / "manufacturing/skyreach.ini"),
            "--center",
            "125,105",
            action,
            "--output",
            str(out / ("frame_upright" + suffix)),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    (out / ("slice" + suffix + ".log")).write_text(run.stdout + run.stderr)
results = []
for label, path in [
    ("Side", D / "slicer/01_frame.gcode"),
    ("Upright", out / "frame_upright.gcode"),
]:
    text = path.read_text()
    row = dict(orientation=label)
    for key in ["filament used [g]", "estimated printing time (normal mode)"]:
        row[key] = re.search("; " + re.escape(key) + " = (.+)", text).group(1)
    # Read actual support extrusion segments for the demonstration.
    points = []
    xyz = [0.0, 0.0, 0.0]
    e = 0.0
    kind = ""
    for line in text.splitlines():
        if line.startswith(";TYPE:"):
            kind = line[6:]
        if line.startswith("G92 E"):
            e = float(line[5:].split()[0])
        if not line.startswith(("G0 ", "G1 ")):
            continue
        values = {k: float(v) for k, v in re.findall(r"([XYZE])(-?[0-9.]+)", line)}
        new = [values.get(k, xyz[i]) for i, k in enumerate("XYZ")]
        if values.get("E", e) > e and "Support material" in kind and new != xyz:
            points.extend(xyz + new)
        xyz = new
        e = values.get("E", e)
    row["support_segments"] = len(points) // 6
    row["support_lines"] = points[::1]
    results.append(row)
(out / "comparison.json").write_text(json.dumps(results))
print(
    json.dumps(
        [{k: v for k, v in r.items() if k != "support_lines"} for r in results],
        indent=2,
    )
)


# Preserve the exact profile in the alternate project and verify standalone reload.
project = out / "frame_upright.3mf"
gcode = (out / "frame_upright.gcode").read_text()
config = gcode.split("; prusaslicer_config = begin", 1)[1].split(
    "; prusaslicer_config = end", 1
)[0]
with zipfile.ZipFile(project) as archive:
    entries = {name: archive.read(name) for name in archive.namelist()}
entries["Metadata/Slic3r_PE.config"] = config.encode()
with zipfile.ZipFile(project, "w", zipfile.ZIP_DEFLATED) as archive:
    for name, data in entries.items():
        archive.writestr(name, data)
subprocess.run(
    [str(exe), str(project), "--export-gcode", "--output", str(out / "reload.gcode")],
    check=True,
    capture_output=True,
)
reloaded = (out / "reload.gcode").read_text()
for key in [
    "layer_height",
    "perimeters",
    "fill_density",
    "support_material",
    "filament_type",
]:
    assert re.search("; " + key + " = (.+)", gcode).group(1) == re.search(
        "; " + key + " = (.+)", reloaded
    ).group(1)
(out / "roundtrip.json").write_text(json.dumps({"standalone_reload": "passed"}))
