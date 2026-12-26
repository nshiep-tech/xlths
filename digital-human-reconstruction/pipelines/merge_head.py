"""Stage 6: replace the coarse head of the body mesh by the separately generated head.

Scale and x,y come from the registration of face_front onto body_front; depth from matching the front surface.
Usage: merge_head.py BODY.glb HEAD.glb OUT.npz --models DIR [--cut Y]
"""
import argparse, json, sys
from pathlib import Path
import fast_simplification
import numpy as np
import trimesh
sys.path.insert(0, str(Path(__file__).parent))
from meshlib import *  # noqa: F403
from texture_from_views import register_face


def load(p, n):
    m = trimesh.load(p, force="mesh"); m.merge_vertices(); m = max(m.split(only_watertight=False), key=lambda q: len(q.faces))
    V, F = np.asarray(m.vertices, float), np.asarray(m.faces)
    if len(F) > n: V, F = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), 1-n/len(F))
    return V.astype(float), F.astype(np.int64)

def keep(V, F, mask):
    F = F[mask[F].all(1)]; u, inv = np.unique(F, return_inverse=True); return V[u], inv.reshape(-1, 3)

def clip(V, F, y, side):
    """Cut by the plane Y=y; side=-1 keeps the part below, +1 the part above."""
    V, F, _ = trimesh.intersections.slice_faces_plane(V, F, [0, side, 0], [0, y, 0])
    return np.array(V), np.array(F, np.int64)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("body"); ap.add_argument("head"); ap.add_argument("out")
    ap.add_argument("--models", required=True); ap.add_argument("--cut", type=float, default=.853); a = ap.parse_args()
    B, FB = load(a.body, 80000); B = normalise(B); H, FH = load(a.head, 80000)
    M, _, _ = register_face(a.models); k = np.hypot(M[0, 0], M[0, 1])
    al = view_rgba("head_front")[..., 3] > 127; ys, xs = np.where(al); lo, hi = H.min(0), H.max(0)
    px = (ys.max()-ys.min()+1)/(hi[1]-lo[1])                  # close-up pixels per head-mesh unit
    c = np.c_[(xs.min()+xs.max())/2+(H[:, 0]-(lo[0]+hi[0])/2)*px, ys.min()+(hi[1]-H[:, 1])*px]
    p = (c-M[:, 2])@np.linalg.inv(M[:, :2]).T                 # to body_front canvas, then to world
    s = N*FRAC; X = (p[:, 0]-N/2)/s+x_mid(B, 0); Y = .5-(p[:, 1]-N/2)/s; Z = H[:, 2]*px/k/s
    H = np.c_[X, Y, Z]
    za = lambda V, F: raster(*project(V, 0, 0), F, N, N)[1]
    zb, zh = za(B, FB), za(H, FH); r = np.zeros((N, N), bool); q = project(np.array([[H[:, 0].mean(), .925, 0]]), 0, 0)[0][0].astype(int)
    r[q[1]-22:q[1]+22, q[0]-18:q[0]+18] = True; ok = r & (zb > -1) & (zh > -1); H[:, 2] += np.median((zb-zh)[ok])
    rep = dict(scale_world_per_unit=round(float(px/k/s), 4), depth_residual_mad=round(float(np.median(abs((zb-zh)[ok]-np.median((zb-zh)[ok])))), 4), cut=a.cut)
    B2, FB2 = clip(B, FB, a.cut, -1); H2, FH2 = clip(H, FH, a.cut-.005, 1)      # 0.5% overlap hides slicing gaps
    # keep the main sheet only: drops hair locks of the old head that hang below the cut
    t = trimesh.Trimesh(B2, FB2, process=False); lab = trimesh.graph.connected_component_labels(t.face_adjacency, node_count=len(FB2))
    B2, FB2 = keep(B2, FB2[lab == np.bincount(lab).argmax()], np.ones(len(B2), bool))
    # match the two neck cross-sections: radius as a function of angle, faded out over 2.5% of height
    rb = B2[abs(B2[:, 1]-a.cut) < 1e-6]; c = np.array([rb[:, 0].min()+rb[:, 0].max(), rb[:, 2].min()+rb[:, 2].max()])/2
    pol = lambda V: (np.arctan2(V[:, 2]-c[1], V[:, 0]-c[0]), np.hypot(V[:, 0]-c[0], V[:, 2]-c[1]))
    rh = clip(H, FH, a.cut, 1)[0]; rh = rh[abs(rh[:, 1]-a.cut) < 1e-6]; tb, qb = pol(rb); th, qh = pol(rh); g = np.linspace(-np.pi, np.pi, 73)
    def prof(t, q, lim):
        v = np.array([np.median(q[(abs(np.angle(np.exp(1j*(t-x)))) < .15) & (q < lim)]) if ((abs(np.angle(np.exp(1j*(t-x)))) < .15) & (q < lim)).any() else np.nan for x in g])
        ok = ~np.isnan(v); return np.interp(g, g[ok], v[ok])
    pb = prof(tb, qb, 1); ph = prof(th, qh, pb.max()*1.25)
    tt, qq = pol(H2); f = np.clip(1-(H2[:, 1]-a.cut)/.025, 0, 1); f0 = f*f*(3-2*f); f = f0*(qq < np.interp(tt, g, ph)*1.12)
    sc = 1+(np.clip(np.interp(tt, g, pb)*.995/np.interp(tt, g, ph), .85, 1.18)-1)*f; sc = np.minimum(sc, np.interp(tt, g, pb)*(1+1.5*(1-f0)**2)/qq)      # head picture includes a bit of shoulder: trim that flare
    H2[:, 0] = c[0]+(H2[:, 0]-c[0])*sc; H2[:, 2] = c[1]+(H2[:, 2]-c[1])*sc
    rep["neck_radius_gap_before"] = round(float(np.median(abs(pb-ph))), 4)
    np.savez(a.out, V=np.r_[B2, H2], F=np.r_[FB2, FH2+len(B2)], head=np.r_[np.zeros(len(B2), bool), np.ones(len(H2), bool)])
    rep.update(body_faces=len(FB2), head_faces=len(FH2)); print(json.dumps(rep))
