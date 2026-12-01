"""Verify cell geometry and compare tracking statistics with the pre-shape run."""
import ast
import json
import re
from pathlib import Path
import numpy as np
import pandas as pd
import pyvista as pv

root = Path(__file__).parent
run = Path("/tmp/opalx-xbox-cell-shape")
mpi = Path("/tmp/opalx-xbox-cell-shape-mpi2")
reference = root.parent / "clone-fix/fixed-single_particle.stat"

def stat(path):
    text = path.read_text()
    cols = [re.search(r"name\s*=\s*([^,\s]+)", block).group(1)
            for block in re.findall(r"&column\b(.*?)&end", text, re.S)]
    rows = []
    for line in text.split("&data", 1)[1].split("&end", 1)[1].splitlines():
        words = line.split()
        if len(words) == len(cols):
            try:
                rows.append([float(x) for x in words])
            except ValueError:
                pass
    return pd.DataFrame(rows, columns=cols)

old, new, parallel = stat(reference), stat(run/"single_particle.stat"), stat(mpi/"single_particle.stat")
assert old.shape == new.shape == parallel.shape
assert old.columns.equals(new.columns) and new.columns.equals(parallel.columns)
difference = float((old-new).abs().max().max())
mpi_difference = float((new-parallel).abs().max().max())
assert difference == 0. and mpi_difference == 0.
values = {}
for node in ast.parse((run/"data/single_particle_ElementPositions.py").read_text()).body:
    if isinstance(node, ast.Assign):
        for name in node.targets:
            if isinstance(name, ast.Name) and name.id in ["numVertices", "color"]:
                values[name.id] = ast.literal_eval(node.value)
mesh = pv.read(run/"data/single_particle_ElementPositions.vtk")
assert values["numVertices"] == [15372, 0] and values["color"] == [7, 0]
assert mesh.n_points == 15372 and mesh.n_cells == 30744
assert np.array_equal(np.unique(mesh.active_scalars, axis=0), [[0, 153, 0, 255]])
# Count actual geometric bulges in exported float coordinates, excluding flanges.
radius = np.hypot(mesh.points[:,0], mesh.points[:,1])
z = mesh.points[:,2]
planes = np.unique(z)
outline = np.array([radius[z == plane].max() for plane in planes])
peaks = ((outline[1:-1] > outline[:-2]) & (outline[1:-1] > outline[2:])
         & (outline[1:-1] > .9*outline.max()))
assert int(peaks.sum()) == 26
report = dict(cells=26, vertices=mesh.n_points, triangles=mesh.n_cells,
              bounds=list(mesh.bounds), stat_rows=len(new),
              final_energy_MeV=float(new.energy.iloc[-1]),
              max_stat_difference=difference, mpi2_max_stat_difference=mpi_difference)
(root/"verification.json").write_text(json.dumps(report, indent=2)+"\n")
print(json.dumps(report, indent=2))
