"""Create genuine PrusaSlicer projects and toolpaths; preserve execution logs."""

from pathlib import Path
import subprocess, json, re

R = Path(__file__).resolve().parents[1]
exe = next((R / "tools" / "prusaslicer").rglob("prusa-slicer-console.exe"))
out = R / "deliverables" / "slicer"
out.mkdir(exist_ok=True)
results = []
for model in sorted((R / "deliverables" / "print_parts").glob("*.stl")):
    common = [
        str(exe),
        str(model),
        "--load",
        str(R / "manufacturing" / "skyreach.ini"),
        "--center",
        "125,105",
    ]
    logs = []
    for action, suffix in [("--export-3mf", ".3mf"), ("--export-gcode", ".gcode")]:
        cmd = common + [action, "--output", str(out / (model.stem + suffix))]
        run = subprocess.run(cmd, capture_output=True, text=True)
        logs.append(" ".join(cmd) + "\n" + run.stdout + "\n" + run.stderr)
        if run.returncode:
            raise RuntimeError(logs[-1])
    (out / (model.stem + ".log")).write_text("\n".join(logs), encoding="utf-8")
    gc = (out / (model.stem + ".gcode")).read_text()
    stats = {}
    for label in [
        "filament used [g]",
        "filament used [mm]",
        "estimated printing time (normal mode)",
        "total filament cost",
    ]:
        m = re.search(r"; " + re.escape(label) + r" = (.+)", gc)
        stats[label] = m.group(1).strip() if m else None
    results.append({"part": model.stem, **stats})
    print(results[-1], flush=True)
(R / "deliverables" / "evidence" / "slicer_results.json").write_text(
    json.dumps(results, indent=2)
)
