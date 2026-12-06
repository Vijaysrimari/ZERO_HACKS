"""Validate evidence and atomically replace the verified submission archive."""

from pathlib import Path
import hashlib
import json
import re
import zipfile

import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
DELIVERABLES = ROOT / "deliverables"
EVIDENCE = DELIVERABLES / "evidence"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_report(name):
    return json.loads((EVIDENCE / name).read_text(encoding="utf-8"))


def main():
    audit = read_report("final_audit_report.json")
    require(audit["passed"], "Final audit failed")
    for relative_path, digest in audit["input_sha256"].items():
        path = ROOT / relative_path
        require(path.is_file(), "Missing audited file " + relative_path)
        require(
            hashlib.sha256(path.read_bytes()).hexdigest() == digest,
            "Rerun final_audit.py after changing " + relative_path,
        )

    geometry = read_report("geometry_report.json")
    require(len(geometry["parts"]) == 9, "Expected nine assembly parts")
    require(
        all(
            part["valid_brep"] and part["watertight"] and part["solids"] == 1
            for part in geometry["parts"]
        ),
        "Invalid geometry",
    )
    require(not geometry["interferences"], "Assembly interference detected")
    require(
        all(
            position["frame_intersection_mm3"] <= 0.05
            for position in geometry["cradle_positions"]
        ),
        "Cradle interference detected",
    )
    for reference in ["desk_collisions", "phone_collisions"]:
        require(not geometry["reference_envelopes"][reference], reference)

    motion = read_report("motion_report.json")
    adjustment = read_report("adjustment_report.json")
    for name, report, expected in [
        ("motion", motion, 25),
        ("adjustment", adjustment, 24),
    ]:
        require(
            report["passed"] and len(report["states"]) == expected,
            "Incomplete " + name + " verification",
        )
        require(
            all(not state["collisions"] for state in report["states"]),
            "Collisions recorded in " + name,
        )

    projects = sorted((DELIVERABLES / "slicer").glob("*.3mf"))
    expected_parts = {part["name"] for part in geometry["parts"]}
    require(
        {path.stem for path in projects} == expected_parts, "Slicer part set mismatch"
    )
    for project in projects:
        with zipfile.ZipFile(project) as archive:
            require(archive.testzip() is None, "Corrupt project " + project.name)
            config = archive.read("Metadata/Slic3r_PE.config").decode()
        for key, value in [
            ("layer_height", "0.2"),
            ("perimeters", "5"),
            ("fill_density", "35%"),
            ("support_material", "1"),
            ("filament_type", "PETG"),
            ("nozzle_diameter", "0.4"),
        ]:
            require(
                re.search(r"; " + key + r" = " + re.escape(value) + r"\s", config),
                project.name + " has unexpected " + key,
            )
    roundtrip = read_report("project_roundtrip.json")
    require(
        len(roundtrip) == len(projects)
        and {record["project"] for record in roundtrip}
        == {path.name for path in projects}
        and all(
            record["reload_without_external_config"] == "passed"
            and record["slicing_exit_code"] == 0
            for record in roundtrip
        ),
        "Standalone slicer reload verification is incomplete",
    )
    stats = read_report("slicer_results.json")
    require(
        len(stats) == 9 and {record["part"] for record in stats} == expected_parts,
        "Slicer statistics part set mismatch",
    )
    grams = sum(float(record["filament used [g]"]) for record in stats)
    cost = sum(float(record["total filament cost"]) for record in stats)
    seconds = sum(
        int(number) * {"h": 3600, "m": 60, "s": 1}[unit]
        for record in stats
        for number, unit in re.findall(
            r"(\d+)([hms])", record["estimated printing time (normal mode)"]
        )
    )
    _, duration = imageio_ffmpeg.count_frames_and_secs(
        str(DELIVERABLES / "SkyReach_walkthrough.mp4")
    )
    require(0 < duration <= 60, "Walkthrough exceeds the duration limit")
    require(
        not read_report("simulation_video.json")["javascript_errors"],
        "Simulation browser errors",
    )
    report = {
        "geometry": "9 valid, single, watertight solids",
        "assembly_intersections": len(geometry["interferences"]),
        "cradle_angles_checked": [
            position["angle_deg"] for position in geometry["cradle_positions"]
        ],
        "motion_samples_passed": len(motion["states"]),
        "adjustment_samples_passed": len(adjustment["states"]),
        "reference_desk_mm": geometry["reference_envelopes"]["desk_thickness_mm"],
        "slicer_projects_checked": len(projects),
        "estimated_filament_g": round(grams, 2),
        "estimated_print_time_hours": round(seconds / 3600, 2),
        "estimated_material_cost_usd": round(cost, 2),
        "cost_basis_usd_per_kg": 25,
        "walkthrough_duration_seconds": duration,
        "physical_tests": "not performed",
        "construction_evidence": "code-based CAD operation tree; organizer acceptance not verified",
    }
    (EVIDENCE / "release_report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    lines = ["# Digital release check", ""]
    lines += [
        "- " + key.replace("_", " ") + " — " + str(value)
        for key, value in report.items()
    ]
    (DELIVERABLES / "RELEASE_REPORT.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    excluded_folders = {
        "walkthrough",
        "tightening",
        "simulation",
        "usage",
        "roundtrip",
        "__pycache__",
    }
    excluded_names = {
        "SkyReach_tightening_explained.mp4",
        "SkyReach_real_world_usage.mp4",
        "narrate_tightening.ps1",
        "clips.txt",
        "SHA256.json",
    }
    files = [ROOT / "README.md", ROOT / "requirements.txt"]
    for folder in ["src", "manufacturing", "submission", "deliverables"]:
        for path in (ROOT / folder).rglob("*"):
            if not path.is_file() or excluded_folders.intersection(
                path.relative_to(ROOT).parts
            ):
                continue
            if path.name in excluded_names or path.suffix in {
                ".wav",
                ".log",
                ".gcode",
                ".pyc",
            }:
                continue
            if path.name.startswith(("video_", "clip_")):
                continue
            files.append(path)
    files = sorted(files)
    manifest = {
        path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in files
    }
    manifest_path = ROOT / "submission/SHA256.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    files.append(manifest_path)
    destination = ROOT / "SkyReach_submission.zip"
    temporary = ROOT / "SkyReach_submission.zip.tmp"
    try:
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in files:
                archive.write(path, path.relative_to(ROOT))
        with zipfile.ZipFile(temporary) as archive:
            require(archive.testzip() is None, "ZIP integrity check failed")
            require(
                set(archive.namelist()) == set(manifest) | {"submission/SHA256.json"},
                "ZIP contents differ from manifest",
            )
            for name, digest in manifest.items():
                require(
                    hashlib.sha256(archive.read(name)).hexdigest() == digest,
                    "ZIP hash mismatch for " + name,
                )
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
    print(json.dumps(report, indent=2))
    print("Verified archive entries:", len(files))
    print("Archive MB:", round(destination.stat().st_size / 1e6, 2))


if __name__ == "__main__":
    main()
