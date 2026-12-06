"""Verify current exported geometry, narrated media and local submission links."""

from pathlib import Path
import array
import ast
import hashlib
import json
import math
import subprocess

import cadquery as cq
import imageio_ffmpeg
import trimesh
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deliverables"


def main():
    for source in (ROOT / "src").glob("*.py"):
        ast.parse(source.read_text(encoding="utf-8-sig"))
    geometry = json.loads((OUT / "evidence/geometry_report.json").read_text())
    verified = []
    for record in geometry["parts"]:
        name = record["name"]
        solid = cq.importers.importStep(str(OUT / "models" / (name + ".step")))
        mesh = trimesh.load(OUT / "print_parts" / (name + ".stl"), force="mesh")
        if (
            not solid.val().isValid()
            or len(solid.solids().vals()) != 1
            or not mesh.is_watertight
        ):
            raise ValueError("Invalid geometry for " + name)
        if abs(solid.val().Volume() - record["volume_mm3"]) > 0.1:
            raise ValueError("Stale geometry report for " + name)
        if abs(abs(mesh.volume) - solid.val().Volume()) / solid.val().Volume() > 0.01:
            raise ValueError("STEP/STL volume mismatch for " + name)
        if any(extent > limit for extent, limit in zip(mesh.extents, [250, 210, 210])):
            raise ValueError("Part exceeds evaluation bed for " + name)
        verified.append(name)
    if len(verified) != 9:
        raise ValueError("Expected nine parts")
    videos = []
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    for name in ["SkyReach_walkthrough.mp4", "SkyReach_usage_narrated.mp4"]:
        path = OUT / name
        frames, seconds = imageio_ffmpeg.count_frames_and_secs(str(path))
        if not 0 < seconds <= 60:
            raise ValueError("Video duration outside submission limit")
        subprocess.run(
            [ffmpeg, "-v", "error", "-i", str(path), "-f", "null", "-"],
            check=True,
            capture_output=True,
        )
        audio = subprocess.run(
            [
                ffmpeg,
                "-v",
                "error",
                "-i",
                str(path),
                "-map",
                "0:a:0",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-f",
                "s16le",
                "-",
            ],
            check=True,
            capture_output=True,
        )
        samples = array.array("h", audio.stdout)
        rms = math.sqrt(sum(value * value for value in samples) / len(samples))
        if rms < 200:
            raise ValueError("Narration missing or too quiet in " + name)
        videos.append(
            dict(file=name, frames=frames, seconds=seconds, audio_rms=round(rms, 2))
        )
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe",
            headless=True,
        )
        page = browser.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        for filename, ready in [
            ("SkyReach_viewer.html", "skyreachReady"),
            ("SkyReach_simulation.html", "simulationReady"),
        ]:
            page.goto((OUT / filename).as_uri())
            page.wait_for_function("window." + ready)
            for href in page.locator("a[href]").evaluate_all(
                '(links)=>links.map(a=>a.getAttribute("href"))'
            ):
                if (
                    not href.startswith(("http:", "https:", "#", "data:"))
                    and not (OUT / href).exists()
                ):
                    raise ValueError("Broken local link " + href)
        browser.close()
    if errors:
        raise ValueError(errors)
    inputs = list((ROOT / "src").glob("*.py")) + list((ROOT / "src").glob("*.js"))
    inputs += list((ROOT / "src").glob("*.html")) + list(
        (ROOT / "src/vendor").glob("*")
    )
    inputs += [
        ROOT / "manufacturing/skyreach.ini",
        ROOT / "README.md",
        ROOT / "requirements.txt",
    ]
    inputs += list((ROOT / "submission").glob("*.md"))
    inputs += list((OUT / "models").glob("*.step")) + list(
        (OUT / "models").glob("*.stl")
    )
    inputs += list((OUT / "print_parts").glob("*.stl")) + list(
        (OUT / "slicer").glob("*.3mf")
    )
    inputs += list((OUT / "evidence").glob("*.json")) + list(
        (OUT / "renders").glob("0*.png")
    )
    inputs += list((OUT / "orientation").glob("*.json")) + list(
        (OUT / "orientation").glob("*.3mf")
    )
    inputs += list((OUT / "fit_coupon").glob("*.3mf")) + list(OUT.glob("*.html"))
    inputs += [OUT / video["file"] for video in videos]
    inputs = sorted(
        set(
            path
            for path in inputs
            if path.name not in ["final_audit_report.json", "release_report.json"]
        )
    )
    hashes = {
        path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in inputs
    }
    report = dict(
        passed=True,
        parts=verified,
        videos=videos,
        browser_errors=errors,
        input_sha256=hashes,
        open_items=[
            "Entrant eligibility and contributions",
            "Official build-window confirmation",
            "Organizer acceptance of code-based construction screenshot",
            "Public links and final submission",
        ],
    )
    (OUT / "evidence/final_audit_report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(
        json.dumps(
            {key: value for key, value in report.items() if key != "input_sha256"},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
