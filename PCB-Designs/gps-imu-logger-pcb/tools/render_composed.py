#!/usr/bin/env python3
"""Render the board: KiCad's exported board solid + each footprint's coloured model, placed
exactly as in the .kicad_pcb (positions from placements.json)."""
import json, sys
import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

board_step, placements, models_dir, out_prefix = sys.argv[1:5]

# board solid = the 1.6 mm slab with the largest footprint
solids = cq.importers.importStep(board_step).solids().vals()
board = max((s for s in solids if abs(s.BoundingBox().zlen - 1.6) < 0.05),
            key=lambda s: s.BoundingBox().xlen * s.BoundingBox().ylen)
bb = board.BoundingBox()
print("board bbox", round(bb.xmin, 2), round(bb.xmax, 2), round(bb.ymin, 2), round(bb.ymax, 2), round(bb.zmin, 2), round(bb.zmax, 2))
# KiCad page coordinates of the board corner (see gen_pcb.py) -> STEP coordinates
KX0, KY0, KW, KH = 100.0, 50.0, 68.0, 77.5
def k2s(x, y):
    sx = bb.xmin + (x - KX0) / KW * bb.xlen
    sy = bb.ymax - (y - KY0) / KH * bb.ylen
    return sx, sy
top = bb.zmax

parts = [(board, (0.07, 0.35, 0.16))]
for p in json.load(open(placements)):
    a = cq.Assembly.importStep(f"{models_dir}/{p['model']}")
    sx, sy = k2s(p["x"], p["y"])
    place = cq.Location(cq.Vector(sx, sy, top), cq.Vector(0, 0, 1), p["rot"])
    for name, node in a.traverse():
        if node.obj is None:
            continue
        chain, n = [], node
        while n is not None:
            chain.append(n); n = n.parent
        loc = place
        for c in reversed(chain):
            loc = loc * c.loc
        shp = node.obj if isinstance(node.obj, cq.Shape) else cq.Compound.makeCompound(node.obj.vals())
        col = node.color.toTuple()[:3] if node.color else (0.72, 0.72, 0.74)
        parts.append((shp.moved(loc), col))

tris, cols = [], []
light = np.array([0.35, -0.45, 0.82]); light /= np.linalg.norm(light)
for shp, col in parts:
    vs, fs = shp.tessellate(0.12, 0.4)
    if not fs:
        continue
    V = np.array([v.toTuple() for v in vs]); T = V[np.array(fs)]
    nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ln = np.linalg.norm(nrm, axis=1); ln[ln == 0] = 1
    sh = 0.5 + 0.5 * np.abs((nrm / ln[:, None]) @ light)
    tris.append(T); cols.append(np.clip(np.array(col)[None, :] * sh[:, None], 0, 1))
tris = np.concatenate(tris); cols = np.concatenate(cols)
mins, maxs = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
ctr = (mins + maxs) / 2; span = (maxs - mins)[:2].max() / 2 * 0.95

def view(elev, azim, fname, size=(12, 10), zoom=1.0):
    fig = plt.figure(figsize=size, dpi=120)
    ax = fig.add_subplot(111, projection="3d")
    e, a = np.radians(elev), np.radians(azim)
    d = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    order = np.argsort(tris.mean(1) @ d)
    ax.add_collection3d(Poly3DCollection(tris[order], facecolors=cols[order], edgecolors="none", linewidths=0))
    s = span / zoom
    ax.set_xlim(ctr[0] - s, ctr[0] + s); ax.set_ylim(ctr[1] - s, ctr[1] + s); ax.set_zlim(ctr[2] - s, ctr[2] + s)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=elev, azim=azim); ax.set_proj_type("ortho"); ax.axis("off")
    fig.subplots_adjust(0, 0, 1, 1); fig.savefig(fname, facecolor="white"); plt.close(fig)
    print("saved", fname)

view(38, -62, out_prefix + "_iso.png", zoom=1.25)
view(90, -90, out_prefix + "_top.png", zoom=1.1)
view(0, -90, out_prefix + "_side.png", (12, 5), zoom=1.1)
