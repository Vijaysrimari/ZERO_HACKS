"""Embed the exact PrusaSlicer G-code configuration in each 3MF and verify reload.
The CLI geometry export in 2.9.7 omits full print settings. Preserve the real
slicer-emitted configuration, then reslice with no external profile.
"""

from pathlib import Path
import re, zipfile, subprocess, json

R = Path(__file__).resolve().parents[1]
D = R / "deliverables"
exe = next((R / "tools" / "prusaslicer").rglob("prusa-slicer-console.exe"))
verify = D / "evidence" / "roundtrip"
verify.mkdir(exist_ok=True)
results = []
for project in sorted((D / "slicer").glob("*.3mf")):
    original = project.with_suffix(".gcode").read_text()
    config = original.split("; prusaslicer_config = begin", 1)[1].split(
        "; prusaslicer_config = end", 1
    )[0]
    with zipfile.ZipFile(project) as z:
        contents = {n: z.read(n) for n in z.namelist()}
    contents["Metadata/Slic3r_PE.config"] = config.encode("utf-8")
    with zipfile.ZipFile(project, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in contents.items():
            z.writestr(name, data)
    output = verify / (project.stem + ".gcode")
    run = subprocess.run(
        [str(exe), str(project), "--export-gcode", "--output", str(output)],
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, run.stderr
    loaded = output.read_text()
    for key in [
        "layer_height",
        "perimeters",
        "fill_density",
        "support_material",
        "filament_type",
        "nozzle_diameter",
    ]:
        a = re.search(r"; " + key + r" = (.+)", original).group(1)
        b = re.search(r"; " + key + r" = (.+)", loaded).group(1)
        assert a == b, (project.name, key, a, b)
    results.append(
        {
            "project": project.name,
            "reload_without_external_config": "passed",
            "slicing_exit_code": run.returncode,
        }
    )
    print(project.name, "reload and slice passed", flush=True)
(D / "evidence" / "project_roundtrip.json").write_text(json.dumps(results, indent=2))
