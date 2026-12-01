"""Orthographic shaded view of actual exported TW triangles; no VTK GUI needed."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import numpy as np
import pyvista as pv

parser = argparse.ArgumentParser()
parser.add_argument("vtk", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
mesh = pv.read(args.vtk)
faces = mesh.cells.reshape(-1, 4)[:, 1:]
points = mesh.points[:, [2, 0, 1]].astype(float)
triangles = points[faces]
normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
normals /= np.linalg.norm(normals, axis=1)[:, None]
# Camera mostly along -Y, with a small view down the beam pipe at the right end.
view = np.array([-.12, -1., .15]); view /= np.linalg.norm(view)
right = np.cross(view, [0., 0., 1.]); right /= np.linalg.norm(right)
up = np.cross(right, view)
projection = np.column_stack((points @ right, points @ up))
front = normals @ view > 0.
faces, normals = faces[front], normals[front]
# Painter order is sufficient for visible outer faces; cull the hidden interior
# bore, whose very long triangles otherwise cross multiple cell silhouettes.
radii = np.hypot(points[:, 1], points[:, 2])
outer = radii[faces].max(axis=1) > .25*radii.max()
faces, normals = faces[outer], normals[outer]
depth = (points[faces] @ view).mean(axis=1)
order = np.argsort(depth)
light = np.array([-.15, -1., 1.]); light /= np.linalg.norm(light)
brightness = .3 + .7*np.clip(normals @ light, 0., 1.)
colors = np.column_stack([.12*brightness, .65*brightness, .22*brightness, np.ones(len(faces))])
fig, ax = plt.subplots(figsize=(14, 2.4), dpi=180)
ax.add_collection(PolyCollection(projection[faces][order], facecolors=colors[order], linewidths=0., rasterized=True))
lo, hi = projection.min(axis=0), projection.max(axis=0)
span = hi-lo
ax.set_xlim(lo[0]-.01*span[0], hi[0]+.01*span[0])
ax.set_ylim(lo[1]-.1*span[1], hi[1]+.1*span[1])
ax.set_aspect("equal", adjustable="box")
ax.set_axis_off()
fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
fig.savefig(args.output, bbox_inches="tight", pad_inches=.03, facecolor="white")
print(args.output)
