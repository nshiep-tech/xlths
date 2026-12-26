"""Shared geometry helpers. World frame: Y up, character faces +Z, height = 1, feet at y=0."""
import json
from pathlib import Path
import cv2
import numba
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GV = ROOT / "assets/generated_views"
N = 1024          # canvas of the prepared views
FRAC = 0.90       # subject height / canvas


@numba.njit(cache=True)
def raster(xy, z, F, H, W):
    """Z-buffer triangle rasteriser (larger z wins). Returns face id (-1 = empty) and barycentrics."""
    fid = np.full((H, W), -1, np.int64); zb = np.full((H, W), -1e9); bc = np.zeros((H, W, 3))
    for f in range(len(F)):
        a, b, c = F[f]
        ax, ay = xy[a]; bx, by = xy[b]; cx, cy = xy[c]
        den = (by-cy)*(ax-cx) + (cx-bx)*(ay-cy)
        if abs(den) < 1e-14: continue
        x0 = max(int(np.floor(min(ax, bx, cx) - .5)), 0); x1 = min(int(np.ceil(max(ax, bx, cx) + .5)), W-1)
        y0 = max(int(np.floor(min(ay, by, cy) - .5)), 0); y1 = min(int(np.ceil(max(ay, by, cy) + .5)), H-1)
        for y in range(y0, y1+1):
            for x in range(x0, x1+1):
                px, py = x+.5, y+.5
                u = ((by-cy)*(px-cx) + (cx-bx)*(py-cy))/den
                v = ((cy-ay)*(px-cx) + (ax-cx)*(py-cy))/den
                w = 1-u-v
                if u < -1e-6 or v < -1e-6 or w < -1e-6: continue
                d = u*z[a] + v*z[b] + w*z[c]
                if d > zb[y, x]:
                    zb[y, x] = d; fid[y, x] = f; bc[y, x, 0] = u; bc[y, x, 1] = v; bc[y, x, 2] = w
    return fid, zb, bc


def rot_y(P, az):
    """Turn world so a camera at azimuth az (degrees, + = the character's left side) looks down -Z."""
    t = np.radians(az); c, s = np.cos(t), np.sin(t)
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    return np.stack([c*x - s*z, y, s*x + c*z], -1)


def project(P, az, x_mid):
    """Orthographic pixel coordinates in a prepared 1024 canvas, plus depth."""
    Q = rot_y(P, az); s = N*FRAC
    return np.stack([N/2 + (Q[..., 0]-x_mid)*s, N/2 + (0.5-Q[..., 1])*s], -1), Q[..., 2]


def x_mid(V, az):
    x = rot_y(V, az)[:, 0]
    return (x.min()+x.max())/2


def silhouette(V, F, az):
    xy, z = project(V, az, x_mid(V, az))
    return raster(xy, z, F.astype(np.int64), N, N)[0] >= 0


def view_rgba(name):
    return cv2.cvtColor(cv2.imread(str(GV/f"{name}.png"), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)


def iou(a, b): return float((a & b).sum() / (a | b).sum())


def normalise(V):
    lo, hi = V.min(0), V.max(0); h = hi[1]-lo[1]
    V = (V - [(lo[0]+hi[0])/2, lo[1], (lo[2]+hi[2])/2]) / h
    return V
