"""Capture the same color-managed WebGL renderer for all submission imagery."""

from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

R = Path(__file__).resolve().parents[1]
D = R / "deliverables"
font = lambda size: ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", size)


def refresh():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe",
            headless=True,
        )
        page = browser.new_page(
            viewport={"width": 1500, "height": 950}, device_scale_factor=1
        )
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        requests = []
        page.on("request", lambda r: requests.append(r.url))
        page.goto((D / "SkyReach_viewer.html").as_uri())
        page.wait_for_function("window.skyreachReady === true")
        page.screenshot(path=str(D / "renders/06_studio_viewer.png"))
        status = page.evaluate("skyreach.status()")
        assert status["components"] == 9 and status["triangles"] > 10000
        assert status["colorSpace"] == "srgb"
        # Exercise model state and image export, not just page loading.
        page.get_by_role("button", name="Exploded", exact=True).click()
        assert page.evaluate("explode")
        page.get_by_role("button", name="Assembled", exact=True).click()
        assert not page.evaluate("explode")
        page.get_by_label("Show Cantilever frame", exact=True).uncheck()
        assert page.evaluate("skyreach.status().visible") == 8
        page.get_by_role("button", name="Reset", exact=True).click()
        assert page.evaluate("skyreach.status().visible") == 9
        page.get_by_label("Show engineering edges", exact=True).check()
        page.get_by_label("Show engineering edges", exact=True).uncheck()
        page.get_by_label("Show ground shadow", exact=True).uncheck()
        page.get_by_label("Show ground shadow", exact=True).check()
        canvas = page.locator("canvas")
        canvas.focus()
        canvas.press("ArrowLeft")
        canvas.press("+")
        canvas.press("f")
        page.get_by_role("button", name="Reset", exact=True).click()
        with page.expect_download() as info:
            page.get_by_role("button", name="Save image", exact=True).click()
        assert info.value.suggested_filename == "SkyReach-studio.png"
        page.set_viewport_size({"width": 390, "height": 844})
        page.screenshot(path=str(D / "renders/07_mobile_viewer.png"))
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert page.evaluate("""() => {
            camera.updateMatrixWorld();
            return meshes.every(mesh => {
                const positions=mesh.geometry.attributes.position;
                for(let i=0;i<positions.count;i++){
                    const v=new THREE.Vector3().fromBufferAttribute(positions,i).applyMatrix4(mesh.matrixWorld).project(camera);
                    if(Math.abs(v.x)>.97 || Math.abs(v.y)>.97)return false;
                }
                return true;
            });
        }"""), "Default mobile camera clips the model"
        page.set_viewport_size({"width": 1680, "height": 1700})
        page.locator("#construction").evaluate("(e)=>e.open=true")
        page.screenshot(path=str(D / "renders/05_cad_viewer_screenshot.png"))
        # Export views use the identical camera, materials and lights as the viewer.
        page.set_viewport_size({"width": 1800, "height": 1100})
        page.add_style_tag(
            content="header,aside{display:none!important}main{display:block;height:100vh}.stage{width:100vw;height:100vh!important}body{overflow:hidden}"
        )
        page.evaluate("document.body.classList.add('export-mode')")
        scenes = [
            ("01_hero", -0.93, 0.40, 270, False),
            ("02_rear", 2.25, 0.42, 285, False),
            ("03_exploded", -0.93, 0.42, 355, True),
            ("04_feature_tree", -0.93, 0.40, 310, False),
        ]
        titles = [
            "Defying gravity. Bringing devices within reach.",
            "Reverse view / positive indexing and twin truss arms",
            "Assembly study / nine printed pieces, no metal fasteners",
            "Original parametric CAD / construction records",
        ]
        for (name, yaw, elevation, span, exploded), title in zip(scenes, titles):
            page.evaluate(
                "(v)=>{skyreach.setExploded(v[3]);skyreach.view(v[0],v[1],v[2]);}",
                [yaw, elevation, span, exploded],
            )
            page.locator(".stage").screenshot(path=str(D / "renders" / f"{name}.png"))
            img = Image.open(D / "renders" / f"{name}.png").convert("RGB")
            draw = ImageDraw.Draw(img)
            draw.text((65, 38), "SKYREACH", font=font(48), fill="#163a49")
            draw.text((65, 105), title, font=font(23), fill="#496673")
            draw.text(
                (65, 1045),
                "CAD prototype  |  actual exported geometry  |  physical performance unverified",
                font=font(18),
                fill="#496673",
            )
            if name == "04_feature_tree":
                draw.rounded_rectangle((1370, 210, 1780, 940), radius=12, fill="white")
                for i, f in enumerate(
                    json.loads((D / "evidence/cad_features.json").read_text())
                ):
                    draw.text(
                        (1390, 235 + i * 76),
                        f["feature"],
                        font=font(20),
                        fill="#163a49",
                    )
                draw.text(
                    (1390, 885), "Source: src/build.py", font=font(18), fill="#496673"
                )
            img.save(D / "renders" / f"{name}.png")
        assert not errors, errors
        assert not any(u.startswith(("http:", "https:")) for u in requests), requests
        report = {
            "renderer": status,
            "javascript_errors": errors,
            "offline_without_network": "passed",
            "explode_assemble_visibility_reset": "passed",
            "edges_shadows_keyboard_png_export": "passed",
            "mobile_no_horizontal_overflow": "passed",
            "source": "actual STEP-derived STL geometry; normals split at 35 degrees",
        }
        (D / "evidence/viewer_check.json").write_text(json.dumps(report, indent=2))
        browser.close()
    print("Verified offline WebGL viewer and refreshed matching renders")


if __name__ == "__main__":
    refresh()
