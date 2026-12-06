"""Render a 3:2 Devpost thumbnail from the exported CAD viewer."""

from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    destination = ROOT / "deliverables/renders/00_thumbnail.png"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe",
            headless=True,
        )
        page = browser.new_page(viewport={"width": 1500, "height": 1000})
        page.goto((ROOT / "deliverables/SkyReach_viewer.html").as_uri())
        page.wait_for_function("window.skyreachReady === true")
        page.add_style_tag(content="""
            header,aside{display:none!important}
            main{display:block;height:100vh}
            .stage{width:100vw;height:100vh!important}
            body{overflow:hidden}
        """)
        page.evaluate("""() => {
            document.body.classList.add('export-mode');
            skyreach.setExploded(false);
            skyreach.view(-0.93, 0.40, 290);
            const label = document.createElement('div');
            label.style.cssText = 'position:fixed;top:38px;left:48px;z-index:20;color:#163a49;font-family:Segoe UI,sans-serif;pointer-events:none';
            label.innerHTML = '<div style="font-size:46px;font-weight:700">SkyReach</div><div style="font-size:23px;margin-top:8px">A little more room on your desk.</div>';
            document.body.appendChild(label);
            const note = document.createElement('div');
            note.style.cssText = 'position:fixed;bottom:25px;left:48px;z-index:20;color:#496673;font:17px Segoe UI,sans-serif';
            note.textContent = 'Nine printed parts | CAD prototype | Physical testing pending';
            document.body.appendChild(note);
        }""")
        page.screenshot(path=str(destination))
        browser.close()
    if destination.stat().st_size >= 5_000_000:
        raise ValueError("Thumbnail exceeds Devpost's 5 MB limit")
    print(destination)


if __name__ == "__main__":
    main()
