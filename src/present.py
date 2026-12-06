"""Render actual tessellated CAD and an offline interactive inspection page."""

from pathlib import Path
import json
import numpy as np
import trimesh
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import to_rgb

R = Path(__file__).resolve().parents[1]
D = R / "deliverables"
colors = [
    "#184c61",
    "#ffb454",
    "#47c8b6",
    "#b9d2de",
    "#f3b552",
    "#f3b552",
    "#e96862",
    "#e96862",
    "#e96862",
]
meshes = [trimesh.load(p, force="mesh") for p in sorted((D / "models").glob("*.stl"))]
names = [p.stem for p in sorted((D / "models").glob("*.stl"))]
offsets = [
    [0, 0, 0],
    [0, -80, -10],
    [0, 0, -25],
    [55, 0, 20],
    [0, 55, 0],
    [0, 55, 35],
    [-10, -40, 0],
    [-10, -40, 35],
    [0, 0, -25],
]
for fname, az, elev, exploded in [
    ("01_hero", -52, 23, False),
    ("02_rear", 130, 25, False),
    ("03_exploded", -55, 24, True),
    ("04_feature_tree", -48, 20, False),
]:
    fig = plt.figure(figsize=(16, 10), facecolor="#f1f5f6")
    ax = fig.add_axes(
        [0.02, 0.1, 0.75 if "tree" in fname else 0.96, 0.78], projection="3d"
    )
    ax.set_facecolor("#f1f5f6")
    for i, (m, c) in enumerate(zip(meshes, colors)):
        tris = m.triangles.copy()
        if exploded:
            tris += np.array(offsets[i])
        light = (
            np.clip(m.face_normals @ np.array([0.3, -0.5, 0.8]), -0.5, 1) * 0.28 + 0.72
        )
        rgb = np.array(to_rgb(c))
        fc = np.clip(light[:, None] * rgb, 0, 1)
        poly = Poly3DCollection(tris, facecolors=fc, edgecolors="none", zsort="average")
        ax.add_collection3d(poly)
    ax.set_xlim(-65, 225 if exploded else 180)
    ax.set_ylim(-115 if exploded else -65, 85)
    ax.set_zlim(-75, 165)
    ax.set_box_aspect((290 if exploded else 245, 200 if exploded else 150, 240))
    ax.view_init(elev, az)
    ax.set_proj_type("ortho")
    ax.set_axis_off()
    fig.text(0.045, 0.93, "SKYREACH", fontsize=32, weight="bold", color="#173b4a")
    fig.text(
        0.045,
        0.885,
        {
            "01_hero": "Defying gravity. Bringing devices within reach.",
            "02_rear": "Reverse view / inspect the twin webs and cradle bracket",
            "03_exploded": "Assembly study / nine printed pieces, no metal fasteners",
            "04_feature_tree": "Original parametric CAD / construction sequence",
        }[fname],
        fontsize=14,
        color="#496673",
    )
    fig.text(
        0.045,
        0.045,
        "CAD PROTOTYPE  |  millimetres  |  PETG evaluation profile  |  physical performance unverified",
        fontsize=10,
        color="#496673",
    )
    if "tree" in fname:
        for i, f in enumerate(
            json.loads((D / "evidence" / "cad_features.json").read_text())
        ):
            fig.text(
                0.75,
                0.81 - i * 0.075,
                f["feature"],
                fontsize=11,
                color="#173b4a",
                weight="bold",
            )
        fig.text(
            0.75,
            0.14,
            "Source: src/build.py\nCode-based CAD feature manifest\nGenerated from actual build records",
            fontsize=9,
            color="#496673",
        )
    fig.savefig(D / "renders" / f"{fname}.png", dpi=150)
    plt.close(fig)
from build_viewer import build

build()
print(
    "Created preliminary renders and WebGL viewer; studio.py produces matching final renders"
)
