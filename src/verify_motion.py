"""Sample rigid-body installation and angle paths against the exported CAD."""

from pathlib import Path
import json, math
import cadquery as cq

R = Path(__file__).resolve().parents[1]
D = R / "deliverables"
parts = [
    cq.importers.importStep(str(p)) for p in sorted((D / "models").glob("[0-9]*.step"))
]


def box(x, y, z, a, b, c):
    return cq.Workplane("XY").box(a, b, c, centered=False).translate((x, y, z))


desk = box(-400, -300, -23, 400, 600, 23)
phone = box(174, -37, 52, 9, 74, 150)
results = []


def check(label, objects):
    collisions = []
    for i, (name, a) in enumerate(objects):
        for other, b in objects[i + 1 :]:
            volume = a.intersect(b).val().Volume()
            if volume > 0.05:
                collisions.append(dict(a=name, b=other, mm3=round(volume, 4)))
    results.append(dict(state=label, collisions=collisions))
    print(label, collisions, flush=True)


for travel in [80, 60, 40, 20, 0]:
    posed = [p for p in parts]
    posed[1] = posed[1].translate((0, 16, 0))
    posed[2] = posed[2].translate((0, 0, -1.6))
    posed[8] = posed[8].translate((-30, 0, 0))
    check(
        f"install x={travel}",
        [("desk", desk)]
        + [(str(i), p.translate((travel, 0, 0))) for i, p in enumerate(posed)],
    )
for travel in [16, 12, 8, 4, 0]:
    posed = list(parts)
    posed[1] = posed[1].translate((0, travel, 0))
    posed[2] = posed[2].translate((0, 0, -travel / 10))
    posed[8] = posed[8].translate((-30, 0, 0))
    check(
        f"wedge y={travel}",
        [("desk", desk)] + [(str(i), p) for i, p in enumerate(posed)],
    )
for travel in [-30, -24, -18, -12, -6, 0]:
    posed = list(parts)
    posed[8] = posed[8].translate((travel, 0, 0))
    check(
        f"lock x={travel}",
        [("desk", desk)] + [(str(i), p) for i, p in enumerate(posed)],
    )
for angle in range(0, -41, -5):

    def rotate(p):
        return p.rotate((132, 0, 35), (132, 1, 35), angle)

    posed = list(parts)
    posed[3] = rotate(posed[3])
    # Index pin and keeper are removed during adjustment.
    objects = [("desk", desk), ("phone", rotate(phone))]
    objects += [(str(i), p) for i, p in enumerate(posed) if i not in [5, 7]]
    if angle in [0, -20, -40]:
        dx = 22 * math.sin(math.radians(angle))
        dz = 22 * (math.cos(math.radians(angle)) - 1)
        objects += [
            ("index", parts[5].translate((dx, 0, dz))),
            ("keeper", parts[7].translate((dx, 0, dz))),
        ]
    check(f"cradle {angle}", objects)
report = dict(
    method="Sampled rigid-body BRep intersections; 0.05 mm3 tolerance",
    states=results,
    passed=all(not r["collisions"] for r in results),
    angle_hole_web_mm=round(44 * math.sin(math.radians(10)) - 5.6, 3),
    limits=[
        "No contact-force, stress, creep, vibration or physical testing",
        "User supports cradle and removes phone during angle adjustment",
        "Horizontal wedge pin axial retention requires fitting tests",
    ],
)
(D / "evidence/motion_report.json").write_text(json.dumps(report, indent=2))
assert report["passed"], "Motion collisions detected"
