"""Build the self-contained WebGL viewer from actual CAD exports."""

from pathlib import Path
import json
import vtk
from vtk.util.numpy_support import vtk_to_numpy

R = Path(__file__).resolve().parents[1]
D = R / "deliverables"
COLORS = [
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
OFFSETS = [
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
LABELS = [
    "Cantilever frame",
    "Locking wedge",
    "Pressure shoe",
    "Phone cradle",
    "Pivot pin",
    "Angle pin",
    "Pivot keeper",
    "Angle keeper",
    "Wedge pin",
]


def build():
    models = []
    for path, color, offset, label in zip(
        sorted((D / "models").glob("*.stl")), COLORS, OFFSETS, LABELS
    ):
        reader = vtk.vtkSTLReader()
        reader.SetFileName(str(path))
        reader.MergingOn()
        reader.Update()
        normals = vtk.vtkPolyDataNormals()
        normals.SetInputConnection(reader.GetOutputPort())
        normals.SetFeatureAngle(35)
        normals.SplittingOn()
        normals.ConsistencyOn()
        normals.ComputePointNormalsOn()
        normals.AutoOrientNormalsOn()
        normals.Update()
        mesh = normals.GetOutput()
        points = vtk_to_numpy(mesh.GetPoints().GetData())
        n = vtk_to_numpy(mesh.GetPointData().GetNormals())
        faces = vtk_to_numpy(mesh.GetPolys().GetData()).reshape(-1, 4)
        assert (faces[:, 0] == 3).all()
        models.append(
            {
                "name": path.stem,
                "label": label,
                "color": color,
                "offset": offset,
                "positions": points.round(5).flatten().tolist(),
                "normals": n.round(6).flatten().tolist(),
                "indices": faces[:, 1:].flatten().tolist(),
            }
        )
    template = (R / "src/viewer_studio.html").read_text(encoding="utf-8")
    library = (
        (R / "src/vendor/three.cjs")
        .read_text(encoding="utf-8")
        .replace("</script", "<\\/script")
    )
    template = template.replace(
        "__THREE__",
        "(function(){const exports={};\n" + library + "\nwindow.THREE=exports;})();",
    )
    template = template.replace(
        "__MODELS__", json.dumps(models, separators=(",", ":"))
    ).replace(
        "__FEATURES__", (D / "evidence/cad_features.json").read_text(encoding="utf-8")
    )
    (D / "SkyReach_viewer.html").write_text(template, encoding="utf-8")
    print("Built offline WebGL viewer with split surface normals")


if __name__ == "__main__":
    build()
