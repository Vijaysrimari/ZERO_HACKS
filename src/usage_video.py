"""Render a deterministic human usage concept at 1080p and 30 fps."""

from pathlib import Path
import json
import subprocess
import wave
import math
import array
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deliverables"


def main():
    work = OUT / "usage"
    work.mkdir(exist_ok=True)
    html = (OUT / "SkyReach_viewer.html").read_text(encoding="utf-8")
    script = (ROOT / "src/usage_scene.js").read_text(encoding="utf-8")
    pagefile = work / "scene.html"
    pagefile.write_text(
        html.replace("</body>", "<script>" + script + "</script></body>"),
        encoding="utf-8",
    )
    output = OUT / "SkyReach_usage_narrated.mp4"
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    narration = [
        "Sit facing the laptop, with the keyboard directly in front of you. SkyReach holds the phone beside your work area.",
        "Both screens face you. Pause typing and glance at the phone to follow the next instruction. The cradle supports the device.",
        "Return to the laptop and continue working with both hands free. This animated concept shows the intended workspace arrangement.",
    ]
    (work / "narration.json").write_text(json.dumps(narration), encoding="utf-8")
    speech_script = work / "narrate.ps1"
    speech_script.write_text(
        """$ErrorActionPreference = 'Stop'
$dir = '__DIR__'
$texts = Get-Content -Raw -Encoding UTF8 (Join-Path $dir 'narration.json') | ConvertFrom-Json
$voice = New-Object -ComObject SAPI.SpVoice
$voice.Rate = 1
for ($i=0; $i -lt $texts.Count; $i++) {
 $stream = New-Object -ComObject SAPI.SpFileStream
 $stream.Open((Join-Path $dir ('voice_' + $i + '.wav')),3,$false)
 $voice.AudioOutputStream = $stream
 [void]$voice.Speak($texts[$i])
 $stream.Close()
}
""".replace("__DIR__", work.as_posix()),
        encoding="utf-8",
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-File", str(speech_script)],
        check=True,
        capture_output=True,
    )
    for index in range(3):
        with wave.open(str(work / f"voice_{index}.wav")) as audio:
            length = audio.getnframes() / audio.getframerate()
        speed = max(1, length / 7.6)
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-i",
                str(work / f"voice_{index}.wav"),
                "-af",
                f"atempo={speed},loudnorm=I=-16:TP=-1.5:LRA=7,apad",
                "-t",
                "8",
                "-ar",
                "48000",
                "-ac",
                "1",
                str(work / f"part_{index}.wav"),
            ],
            check=True,
            capture_output=True,
        )
    listing = work / "audio.txt"
    listing.write_text(
        "\n".join(
            "file '" + (work / f"part_{index}.wav").as_posix() + "'"
            for index in range(3)
        )
    )
    narration_file = work / "narration.wav"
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
            str(narration_file),
        ],
        check=True,
        capture_output=True,
    )
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe",
            headless=True,
        )
        page = browser.new_page(
            viewport={"width": 1920, "height": 1080}, device_scale_factor=1
        )
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(pagefile.as_uri())
        page.wait_for_function("window.usageReady")
        for index, time in enumerate([3, 12, 20]):
            page.evaluate("usageFrame", time)
            page.screenshot(path=str(work / f"preview_{index}.png"))
        with (work / "encode.log").open("w") as log:
            process = subprocess.Popen(
                [
                    ffmpeg,
                    "-y",
                    "-f",
                    "image2pipe",
                    "-vcodec",
                    "mjpeg",
                    "-r",
                    "30",
                    "-i",
                    "-",
                    "-i",
                    str(narration_file),
                    "-map",
                    "0:v:0",
                    "-map",
                    "1:a:0",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "medium",
                    "-crf",
                    "16",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                    "-t",
                    "24",
                    "-movflags",
                    "+faststart",
                    str(output),
                ],
                stdin=subprocess.PIPE,
                stderr=log,
            )
            for frame in range(720):
                page.evaluate("usageFrame", frame / 30)
                process.stdin.write(page.screenshot(type="jpeg", quality=98))
                if frame % 150 == 0:
                    print("Rendered", frame // 30, "seconds", flush=True)
            process.stdin.close()
            assert process.wait() == 0
        browser.close()
    assert not errors, errors
    frames, duration = imageio_ffmpeg.count_frames_and_secs(str(output))
    assert frames == 720 and abs(duration - 24) < 0.1
    check = subprocess.run(
        [ffmpeg, "-v", "error", "-i", str(output), "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    assert check.returncode == 0 and not check.stderr
    decoded_audio = work / "decoded_audio.wav"
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(output),
            "-map",
            "0:a:0",
            "-ac",
            "1",
            "-ar",
            "48000",
            "-c:a",
            "pcm_s16le",
            str(decoded_audio),
        ],
        check=True,
        capture_output=True,
    )
    with wave.open(str(decoded_audio)) as audio:
        samples = array.array("h", audio.readframes(audio.getnframes()))
    rms = math.sqrt(sum(sample * sample for sample in samples) / len(samples))
    assert rms > 200, "Encoded narration is too quiet or silent"
    (work / "verification.json").write_text(
        json.dumps(
            {
                "frames": frames,
                "duration_seconds": duration,
                "resolution": "1920x1080",
                "fps": 30,
                "javascript_errors": errors,
                "full_decode": "passed",
                "audio": "AAC narration, three synchronized chapters",
                "decoded_audio_rms": round(rms, 2),
                "content": "Animated human usage concept; prescribed movement",
            },
            indent=2,
        )
    )
    print(output)


if __name__ == "__main__":
    main()
