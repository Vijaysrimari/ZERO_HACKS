"""SkyReach original parametric CAD. Units: mm. Run from repository root."""

from pathlib import Path
import json, math
import cadquery as cq
import trimesh

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deliverables"
for d in ["models", "print_parts", "renders", "evidence"]:
    (OUT / d).mkdir(parents=True, exist_ok=True)
features = []


def box(x, y, z, dx, dy, dz):
    return cq.Workplane("XY").box(dx, dy, dz, centered=False).translate((x, y, z))


def yzpoly(points, x, length):
    return cq.Workplane("YZ", origin=(x, 0, 0)).polyline(points).close().extrude(length)


def xzpoly(points, y, thickness):
    return (
        cq.Workplane("XZ", origin=(0, y, 0)).polyline(points).close().extrude(thickness)
    )


def bore(x, y, z, r, length):
    return cq.Workplane("XZ", origin=(x, y, z)).circle(r).extrude(length)


def record(name, description):
    features.append({"feature": name, "operation": description})


# C saddle: 32 mm open throat; upper jaw at desk top z=0.
body = (
    box(0, -25, -42, 12, 50, 54)
    .union(box(-50, -25, 0, 62, 50, 12))
    .union(box(-50, -25, -42, 62, 50, 10))
)
record("01 Saddle", "Union spine, upper contact jaw, lower wedge shelf; 32 mm throat")
# Two side truss webs, flat side printing keeps continuous perimeter load path.
web = [(10, 12), (137, 36), (144, 28), (12, -18)]
cut = [(27, 9), (112, 27), (31, -3)]
for y in [-17, 25]:
    body = body.union(xzpoly(web, y, 8).cut(xzpoly(cut, y + 1, 10)))
body = body.union(box(9, -25, 4, 13, 50, 8))
record(
    "02 Twin truss arms", "Two 8 mm webs, triangular lightening windows, cross brace"
)
PX, PZ = 132, 35
for y in [-17, 25]:
    end = bore(PX, y, PZ, 28, 8).cut(bore(PX, y + 1, PZ, 4.3, 10))
    for a in [0, -20, -40]:
        rad = math.radians(a)
        end = end.cut(
            bore(PX + 22 * math.sin(rad), y + 1, PZ + 22 * math.cos(rad), 2.8, 10)
        )
    body = body.union(end)
# Lock hole beneath wedge, with printable retention pin.
body = body.union(box(-64, -25, -42, 14, 50, 10))
body = body.union(box(-68, -25, -42, 5, 50, 17))
body = body.cut(cq.Workplane("YZ", origin=(-69, 0, -28.5)).circle(2.3).extrude(8))
body = body.cut(bore(PX, 26, PZ, 4.3, 52))
for a in [0, -20, -40]:
    rad = math.radians(a)
    body = body.cut(bore(PX + 22 * math.sin(rad), 26, PZ + 22 * math.cos(rad), 2.8, 52))
body = body.union(box(-5, -25, -32, 4, 50, 7))
record(
    "03 Fork journals", "8.6 mm pivot and 5.6 mm indexing holes at 0 / 20 / 40 degrees"
)

# Transverse wedge and floating shoe. Matched 1:10 ramps.
wedge = yzpoly([(-42, -32), (42, -32), (42, -24), (28, -24), (-42, -31)], -44, 38)
wedge = wedge.union(box(-48, -48, -32, 46, 6, 8))
wedge = wedge.union(box(-62, -42, -32, 18, 84, 8))
wedge = wedge.union(box(-49, -22, -28, 4, 44, 3.5))
for yy in range(-16, 17, 8):
    wedge = wedge.cut(
        cq.Workplane("YZ", origin=(-63, yy, -28.5)).circle(2.3).extrude(20)
    )
record(
    "04 Wedge",
    "1:10 ramp; 8 mm index pitch gives 0.8 mm vertical adjustment; horizontal lock accessed below desk",
)
shoe = yzpoly([(-22, -29), (22, -24.6), (22, -23), (-22, -23)], -44, 38)
record(
    "05 Pressure shoe",
    "Horizontal desk contact; complementary ramp at nominal contact; preload requires physical calibration",
)

# Cradle: 90 mm wide, open window and charging relief; pivot boss fits between fork cheeks.
cradle = box(143, -45, 47, 5, 90, 93)
cradle = cradle.cut(box(142, -30, 70, 7, 60, 51))
cradle = cradle.union(box(143, -45, 47, 22, 90, 5)).union(box(162, -45, 47, 3, 90, 12))
cradle = cradle.cut(box(148, -9, 46, 18, 18, 14))
for yy in [-45, 42]:
    cradle = cradle.union(box(143, yy, 51, 15, 3, 30))
cradle = cradle.translate((26, 0, 0))
cradle = cradle.union(box(128, -16.6, 32, 46, 33.2, 22))
cradle = cradle.union(bore(PX, 16.6, PZ, 12, 33.2))
cradle = cradle.cut(bore(PX, 18, PZ, 4.3, 36))
cradle = cradle.cut(bore(PX, 18, PZ + 22, 2.8, 36))
# Index hole must intersect the bracket at z=57: add vertical lug around it.
cradle = cradle.union(box(127, -16.6, 48, 16, 33.2, 16)).cut(
    bore(PX, 18, PZ + 22, 2.8, 36)
)
record(
    "06 Cradle",
    "Open back, 18 mm charging relief, retaining lip, pivot lug and index bore",
)


def pin(radius, length, head=7):
    p = cq.Workplane("XY").circle(radius).extrude(length)
    return p.union(cq.Workplane("XY").circle(head).extrude(2.4))


pivot = pin(3.95, 64, 7)
# Cross hole and removable printed keeper positively retain pivot.
pivot = pivot.cut(cq.Workplane("XZ", origin=(0, 6, 60)).circle(1.65).extrude(12))
index = pin(2.45, 64, 6).cut(
    cq.Workplane("XZ", origin=(0, 6, 60)).circle(1.65).extrude(12)
)
keeper = pin(1.35, 13, 3)
clamp_pin = pin(1.95, 26, 3)
record(
    "07 Captive pins",
    "Printed pivot and index pins with transverse printed keepers; no screws",
)


# All coordinates below are assembly coordinates.
def along_y(p, x, y, z):
    return p.rotate((0, 0, 0), (1, 0, 0), 90).translate((x, y, z))


parts = {
    "01_frame": body,
    "02_wedge": wedge,
    "03_shoe": shoe,
    "04_cradle": cradle,
    "05_pivot_pin": along_y(pivot, PX, 28, PZ),
    "06_index_pin": along_y(index, PX, 28, PZ + 22),
    "07_pivot_keeper": keeper.rotate((0, 0, 0), (1, 0, 0), 180).translate(
        (PX, -32, PZ + 7)
    ),
    "08_index_keeper": keeper.rotate((0, 0, 0), (1, 0, 0), 180).translate(
        (PX, -32, PZ + 22 + 7)
    ),
    "09_wedge_pin": clamp_pin.rotate((0, 0, 0), (0, 1, 0), 90).translate(
        (-71, 0, -28.5)
    ),
}
record(
    "08 Assembly",
    "Nine printed pieces including two keeper pins; desk and phone are reference objects only",
)
colors = [
    "#184c61",
    "#ffb454",
    "#47c8b6",
    "#e7eff3",
    "#f3b552",
    "#f3b552",
    "#e96862",
    "#e96862",
    "#e96862",
]
assembly = cq.Assembly(name="SkyReach")
report = {"units": "mm", "physical_tested": False, "parts": [], "interferences": []}
for (name, p), color in zip(parts.items(), colors):
    cq.exporters.export(p, str(OUT / "models" / f"{name}.step"))
    cq.exporters.export(
        p, str(OUT / "models" / f"{name}.stl"), tolerance=0.08, angularTolerance=0.1
    )
    assembly.add(p, name=name, color=cq.Color(color))
    # Flat side printing for frame and cradle; flat ramp bottom for wedge.
    if name in ["01_frame", "04_cradle"]:
        q = p.rotate((0, 0, 0), (1, 0, 0), 90)
    elif name in [
        "05_pivot_pin",
        "06_index_pin",
        "07_pivot_keeper",
        "08_index_keeper",
        "09_wedge_pin",
    ]:
        q = {
            "05_pivot_pin": pivot,
            "06_index_pin": index,
            "07_pivot_keeper": keeper,
            "08_index_keeper": keeper,
            "09_wedge_pin": clamp_pin,
        }[name]
    elif name == "03_shoe":
        q = p.rotate((0, 0, 0), (1, 0, 0), 180)
    else:
        q = p
    bb = q.val().BoundingBox()
    q = q.translate((-bb.xmin, -bb.ymin, -bb.zmin))
    cq.exporters.export(
        q,
        str(OUT / "print_parts" / f"{name}.stl"),
        tolerance=0.08,
        angularTolerance=0.1,
    )
    mesh = trimesh.load(OUT / "print_parts" / f"{name}.stl", force="mesh")
    report["parts"].append(
        {
            "name": name,
            "valid_brep": p.val().isValid(),
            "solids": len(p.solids().vals()),
            "watertight": bool(mesh.is_watertight),
            "volume_mm3": round(p.val().Volume(), 2),
            "print_bounds_mm": mesh.extents.round(2).tolist(),
        }
    )
for i, (na, a) in enumerate(parts.items()):
    for nb, b in list(parts.items())[i + 1 :]:
        v = a.intersect(b).val().Volume()
        if v > 0.05:
            report["interferences"].append({"a": na, "b": nb, "mm3": round(v, 3)})
assembly.save(str(OUT / "models" / "SkyReach_assembly.step"))
report["cradle_positions"] = []
for angle in [0, -20, -40]:
    rotated = cradle.rotate((PX, 0, PZ), (PX, 1, PZ), angle)
    report["cradle_positions"].append(
        {
            "angle_deg": angle,
            "frame_intersection_mm3": round(rotated.intersect(body).val().Volume(), 5),
        }
    )
desk = box(-90, -65, -23, 90, 130, 23)
phone = box(174, -37, 52, 9, 74, 150)
report["reference_envelopes"] = {
    "desk_thickness_mm": 23,
    "phone_mm": [9, 74, 150],
    "desk_collisions": [],
    "phone_collisions": [],
}
for name, p in parts.items():
    for ref, obj in [("desk", desk), ("phone", phone)]:
        v = p.intersect(obj).val().Volume()
        if v > 0.05:
            report["reference_envelopes"][ref + "_collisions"].append(
                {"part": name, "mm3": round(v, 3)}
            )
(OUT / "evidence" / "cad_features.json").write_text(json.dumps(features, indent=2))
(OUT / "evidence" / "geometry_report.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
