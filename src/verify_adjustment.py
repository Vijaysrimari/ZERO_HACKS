"""Check the phone and index fastener removal sequence at each indexed angle."""

from pathlib import Path
import json, math
import cadquery as cq

R = Path(__file__).resolve().parents[1]
D = R / "deliverables"
parts = [
    cq.importers.importStep(str(p)) for p in sorted((D / "models").glob("[0-9]*.step"))
]
phone = cq.Workplane("XY").box(9, 74, 150, centered=False).translate((174, -37, 52))
desk = cq.Workplane("XY").box(400, 600, 23, centered=False).translate((-400, -300, -23))
results = []
for angle in [0, -20, -40]:
    rad = math.radians(angle)
    for label, lift, keeper, pin in [
        ("phone", 40, 0, 0),
        ("phone", 90, 0, 0),
        ("phone", 170, 0, 0),
        ("keeper", 170, 12, 0),
        ("keeper", 170, 24, 0),
        ("index", 170, 24, 30),
        ("index", 170, 24, 60),
        ("index", 170, 24, 90),
    ]:
        posed = list(parts)
        posed[3] = posed[3].rotate((132, 0, 35), (132, 1, 35), angle)
        posed[5] = posed[5].translate(
            (22 * math.sin(rad), pin, 22 * (math.cos(rad) - 1))
        )
        posed[7] = posed[7].translate(
            (22 * math.sin(rad), 0, 22 * (math.cos(rad) - 1) + keeper)
        )
        ref = phone.translate((0, 0, lift)).rotate((132, 0, 35), (132, 1, 35), angle)
        objects = [("desk", desk), ("phone", ref)] + [
            (str(i), p) for i, p in enumerate(posed)
        ]
        collisions = []
        for i, (name, a) in enumerate(objects):
            for other, b in objects[i + 1 :]:
                v = a.intersect(b).val().Volume()
                if v > 0.05:
                    collisions.append(dict(a=name, b=other, mm3=round(v, 3)))
        results.append(
            dict(
                angle=angle,
                stage=label,
                phone_lift=lift,
                keeper_lift=keeper,
                index_travel=pin,
                collisions=collisions,
            )
        )
        print(angle, label, lift, keeper, pin, collisions, flush=True)
report = dict(
    method="Sampled intersections at the three indexed positions",
    states=results,
    passed=all(not r["collisions"] for r in results),
)
(D / "evidence/adjustment_report.json").write_text(json.dumps(report, indent=2))
assert report["passed"]
