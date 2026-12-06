"""Build the offline real-time demonstration and capture its deterministic timeline."""

from pathlib import Path
import json, subprocess
import imageio_ffmpeg
from playwright.sync_api import sync_playwright
from build_viewer import build

R = Path(__file__).resolve().parents[1]
D = R / "deliverables"


def main():
    build()
    comparison = json.loads((D / "orientation/comparison.json").read_text())
    motion = json.loads((D / "evidence/motion_report.json").read_text())
    assert motion["passed"]
    html = (D / "SkyReach_viewer.html").read_text(encoding="utf-8")
    script = (
        "const orientationData="
        + json.dumps(comparison)
        + ";"
        + (R / "src/simulation.js").read_text(encoding="utf-8")
    )
    html = html.replace("</body>", "<script>" + script + "</script></body>")
    pagefile = D / "SkyReach_simulation.html"
    pagefile.write_text(html, encoding="utf-8")
    out = D / "simulation"
    out.mkdir(exist_ok=True)
    speeches = [
        "Can I install it as shown? Slide the saddle over the desk. Advance the wedge to raise the shoe. The revised lock enters horizontally below the tabletop. Sampled collision checks pass. Actual clamping force still needs measurement.",
        "What keeps the phone seated? Remove the phone and index pin before adjusting. Rearward tilt directs gravity toward the backrest. The lower lip supports the base, while side rails locate the phone. Reinsert the pin at twenty or forty degrees.",
        "Why this print orientation? Upright needs support beneath suspended surfaces. Without it, those layers risk sagging and poor fit. Side printing places the truss webs in the layer plane and saves twelve grams and one hour forty-five minutes. Orange lines are actual support toolpaths.",
        "All twenty-five sampled motion states pass. Nine solids are valid. These digital checks prepare the design for physical grip, retention and strength tests.",
    ]
    (out / "narration.json").write_text(json.dumps(speeches), encoding="utf-8")
    ps = """$ErrorActionPreference = 'Stop'
$dir = '__DIR__'
$texts = Get-Content -Raw -Encoding UTF8 (Join-Path $dir 'narration.json') | ConvertFrom-Json
$voice = New-Object -ComObject SAPI.SpVoice
$voice.Rate = 2
for ($i=0; $i -lt $texts.Count; $i++) {
 $stream = New-Object -ComObject SAPI.SpFileStream
 $stream.Open((Join-Path $dir ("voice_" + $i + ".wav")),3,$false)
 $voice.AudioOutputStream = $stream
 [void]$voice.Speak($texts[$i])
 $stream.Close()
}
""".replace("__DIR__", out.as_posix())
    psfile = out / "narrate.ps1"
    psfile.write_text(ps)
    subprocess.run(
        ["powershell", "-NoProfile", "-File", str(psfile)],
        check=True,
        capture_output=True,
    )
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    durations = [19, 15, 15, 9]
    import wave

    for i, length in enumerate(durations):
        with wave.open(str(out / f"voice_{i}.wav")) as wav:
            actual = wav.getnframes() / wav.getframerate()
        speed = max(1, actual / (length - 0.5))
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-i",
                str(out / f"voice_{i}.wav"),
                "-af",
                f"atempo={speed},apad",
                "-t",
                str(length),
                "-ar",
                "24000",
                "-ac",
                "1",
                str(out / f"padded_{i}.wav"),
            ],
            check=True,
            capture_output=True,
        )
    listing = out / "audio.txt"
    listing.write_text(
        "\n".join(
            "file '" + (out / f"padded_{i}.wav").as_posix() + "'" for i in range(4)
        )
    )
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(listing),
            str(out / "narration.wav"),
        ],
        check=True,
        capture_output=True,
    )
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe",
            headless=True,
        )
        page = browser.new_page(
            viewport={"width": 1280, "height": 720}, device_scale_factor=1
        )
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(pagefile.as_uri())
        page.wait_for_function("window.simulationReady")
        page.evaluate("window.captureMode=true")
        page.add_style_tag(
            content="#controls{display:none!important}#detail{max-width:1150px}"
        )
        for i, t in enumerate([3, 8, 13, 26, 32, 37, 45, 53]):
            page.evaluate("simulationFrame", t)
            page.screenshot(path=str(out / f"check_{i}.png"))
        log = (out / "encode.log").open("w")
        proc = subprocess.Popen(
            [
                ffmpeg,
                "-y",
                "-f",
                "image2pipe",
                "-vcodec",
                "mjpeg",
                "-r",
                "24",
                "-i",
                "-",
                "-i",
                str(out / "narration.wav"),
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "19",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-t",
                "58",
                "-movflags",
                "+faststart",
                str(D / "SkyReach_walkthrough.mp4"),
            ],
            stdin=subprocess.PIPE,
            stderr=log,
        )
        for frame in range(58 * 24):
            page.evaluate("simulationFrame", frame / 24)
            proc.stdin.write(page.screenshot(type="jpeg", quality=92))
            if frame % 240 == 0:
                print("Captured", frame // 24, "seconds", flush=True)
        proc.stdin.close()
        assert proc.wait() == 0
        log.close()
        browser.close()
    assert not errors, errors
    frames, seconds = imageio_ffmpeg.count_frames_and_secs(
        str(D / "SkyReach_walkthrough.mp4")
    )
    assert 57.9 <= seconds <= 60
    (D / "evidence/simulation_video.json").write_text(
        json.dumps(
            dict(
                duration_seconds=seconds,
                frames=frames,
                javascript_errors=errors,
                motion_states=len(motion["states"]),
                renderer="Chrome WebGL, actual CAD meshes and support toolpaths",
                physical_tested=False,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
