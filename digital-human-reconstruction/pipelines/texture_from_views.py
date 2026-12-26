"""Stage 4/6: unwrap a mesh and bake colour by projecting the reference views.

Input: raw .glb, or the .npz of merge_head.py (then the close-ups texture the head).
Body parts (from the pose joints) reject colours that cannot belong to them, e.g. legging grey on a sleeve.
Provenance per texel: 1 seen in a view, 2 mirrored from the left side, 3 filled from neighbours.
Lighting stays baked in; this is not a PBR skin material.
Usage: texture_from_views.py MESH OUT_DIR --models DIR [--joints J.json] [--tex 4096]
"""
import argparse, json, sys
from pathlib import Path
import cv2
import fast_simplification
import numpy as np
import trimesh
import xatlas
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).parent))
from meshlib import *  # noqa: F403


def landmarks(model, rgba, box=None):
    import mediapipe as mp
    im = (rgba[..., :3]*(rgba[..., 3:]/255.)+205*(1-rgba[..., 3:]/255.)).astype(np.uint8); ox = oy = 0; k = 1
    if box is not None:                       # small face: crop and enlarge first
        x0, y0, x1, y1 = box; k = 4; ox, oy = x0, y0
        im = cv2.resize(im[y0:y1, x0:x1], None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    r = model.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(im)))
    return np.array([[p.x*im.shape[1]/k+ox, p.y*im.shape[0]/k+oy] for p in r.face_landmarks[0]], np.float32)


def register_face(models):
    """Similarity body_front canvas -> face_front canvas from 478 landmarks."""
    from mediapipe.tasks.python import vision, BaseOptions
    fl = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=f"{models}/face_landmarker.task")))
    bf = view_rgba("body_front"); ys, xs = np.where(bf[..., 3] > 127); top = ys.min(); cx = int(xs[ys < top+140].mean())
    Lb, Lf = landmarks(fl, bf, (cx-90, top-10, cx+90, top+170)), landmarks(fl, view_rgba("face_front"))
    M, _ = cv2.estimateAffinePartial2D(Lb, Lf, method=cv2.LMEDS); k = np.hypot(M[0, 0], M[0, 1])
    res = np.linalg.norm(Lb@M[:, :2].T+M[:, 2]-Lf, axis=1)/k
    return M, Lb, dict(median_px=round(float(np.median(res)), 2), max_px=round(float(res.max()), 2), scale=round(float(k), 2))


def sample(I, xy, f=cv2.INTER_LINEAR):
    x, y = (xy.astype(np.float32)-.5).T
    return np.concatenate([cv2.remap(I, x[i:i+30000, None], y[i:i+30000, None], f).reshape(len(x[i:i+30000]), -1) for i in range(0, len(x), 30000)])


def body_part(P, J):
    """0 torso/other, 1 sleeve, 2 hand, 3 leg covered by leggings, 4 ankle+shoe."""
    segs = []
    for s in "LR":
        segs += [(f"shoulder_{s}", f"elbow_{s}", 1), (f"elbow_{s}", f"wrist_{s}", 1), (f"wrist_{s}", f"hand_{s}", 2), (f"hip_{s}", f"knee_{s}", 3), (f"knee_{s}", f"ankle_{s}", 3), (f"ankle_{s}", f"toe_{s}", 4)]
    segs += [("hips", "spine", 0), ("spine", "chest", 0), ("chest", "neck", 0)]
    R = {0: .075, 1: .032, 2: .026, 3: .055, 4: .035}      # rough limb radii, so the nearest *surface* wins
    D = []
    for h, t, _ in segs:
        A, d = np.array(J[h]), np.array(J[t])-np.array(J[h]); u = np.clip((P-A)@d/(d@d), 0, 1); D.append(np.linalg.norm(P-(A+u[:, None]*d), axis=1)/R[_])
    return np.array([s[2] for s in segs])[np.argmin(D, 0)]


def lab(c): return cv2.cvtColor((c.reshape(-1, 1, 3)/255).astype(np.float32), cv2.COLOR_RGB2LAB).reshape(-1, 3)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("mesh"); ap.add_argument("out"); ap.add_argument("--models", required=True)
    ap.add_argument("--joints"); ap.add_argument("--faces", type=int, default=120000); ap.add_argument("--tex", type=int, default=4096)
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); info = {}
    A = {n: view_rgba(n)[..., 3] > 127 for n in ("body_front", "body_left", "body_back")}
    if a.mesh.endswith(".npz"):
        z = np.load(a.mesh); V, F, hv = z["V"], z["F"], z["head"]
    else:
        m = trimesh.load(a.mesh, force="mesh"); m.merge_vertices(); parts = m.split(only_watertight=False); m = max(parts, key=lambda p: len(p.faces))
        info.update(components=len(parts), raw_faces=len(m.faces), watertight=bool(m.is_watertight), euler=int(m.euler_number))
        V, F = np.asarray(m.vertices), np.asarray(m.faces)
        if len(F) > a.faces: V, F = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), 1-a.faces/len(F))
        V = normalise(V.astype(float)); hv = np.zeros(len(V), bool)
        sc = {q: iou(silhouette(rot_y(V, q), F, 0), A["body_front"])+iou(silhouette(rot_y(V, q), F, 90), A["body_left"]) for q in (0, 90, 180, 270)}
        q = max(sc, key=sc.get); V = normalise(rot_y(V, q)); info.update(orientation_scores={k: round(v, 3) for k, v in sc.items()}, applied_turn=q)
    info["silhouette_iou"] = {n: round(iou(silhouette(V, F, az), A[n]), 3) for n, az in (("body_front", 0), ("body_left", 90), ("body_back", 180))}
    vm, F2, uv = xatlas.parametrize(V.astype(np.float32), F.astype(np.uint32)); V2 = V[vm]; F2 = F2.astype(np.int64); T = a.tex
    nrm = trimesh.Trimesh(V, F, process=False).vertex_normals[vm]; print("unwrapped", len(V2), flush=True)
    fid, _, bc = raster(uv.astype(float)*T, np.zeros(len(uv)), F2, T, T); ty, tx = np.where(fid >= 0); tri = F2[fid[ty, tx]]; b = bc[ty, tx][..., None]
    P = (V2[tri]*b).sum(1); Nn = (nrm[tri]*b).sum(1); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True)+1e-9
    isH = hv[vm][tri[:, 0]]; part = body_part(P, json.loads(Path(a.joints).read_text())) if a.joints else np.zeros(len(P), int); part[isH] = 9
    del tri, b, bc, fid
    M, Lb, info["face_closeup_registration"] = register_face(a.models)
    fmask = np.zeros((N, N), np.float32); cv2.fillConvexPoly(fmask, cv2.convexHull(Lb).astype(np.int32), 1); fmask = cv2.GaussianBlur(cv2.erode(fmask, np.ones((5, 5))), (0, 0), 3)

    # (image, azimuth, mirrored, texels, weight, uv-mapping)
    jobs = [("body_front", 0, 0, ~isH, 1), ("body_back", 180, 0, ~isH, 1), ("body_left", 90, 0, ~isH, .5), ("body_left", -90, 1, ~isH, .3)]
    if hv.any(): jobs += [("head_front", 0, 0, isH, 3), ("head_left", 90, 0, isH, 1), ("head_left", -90, 1, isH, .8), ("body_back", 180, 0, isH, 1)]
    col = np.zeros((len(P), 3)); wt = np.zeros(len(P)); direct = np.zeros(len(P), bool); frontal = np.zeros(len(P), bool)
    Vh = V[hv] if hv.any() else None
    for name, az, mir, sel, gain in jobs:
        im = view_rgba(name); im = im[:, ::-1].copy() if mir else im; idx = np.where(sel)[0]; Pi, Ni = P[idx], Nn[idx]
        al = cv2.erode((im[..., 3] > 200).astype(np.uint8), np.ones((5, 5) if name.startswith("head") else (9, 9))); xm = x_mid(V, az)
        # visibility + depth-discontinuity rejection, in a canvas zoomed on the head when needed
        zoom = 5 if name.startswith("head") else 1
        def to(Q):
            xy, z = project(Q, az, xm)
            return ((xy-ctr)*zoom+N/2 if zoom > 1 else xy), z
        ctr = project(Vh.mean(0, keepdims=True), az, xm)[0][0] if zoom > 1 else None
        xyv, zv = to(V); zb = raster(xyv, zv, F.astype(np.int64), N, N)[1].astype(np.float32); xy, z = to(Pi)
        k = np.ones((3, 3)); zmx, zmn = cv2.dilate(zb, k), cv2.erode(np.where(zb < -100, 9, zb).astype(np.float32), k)
        edge = cv2.dilate(((zmx-zmn) > .02).astype(np.uint8), k) if zoom == 1 else ((zmx-zmn) > .02).astype(np.uint8)
        vis = (z > sample(zb, xy, cv2.INTER_NEAREST)[:, 0]-(.004 if zoom > 1 else .008)) & (sample(edge, xy, cv2.INTER_NEAREST)[:, 0] == 0)
        if zoom > 1:                                   # head view: match its silhouette box to the picture's
            hx = to(Vh)[0]; Y, X = np.where(im[..., 3] > 127)
            if az == 0:
                ixy = project(Pi, 0, xm)[0]@M[:, :2].T+M[:, 2]
            else:
                s = (np.percentile(X, 99.8)-np.percentile(X, .2))/(np.percentile(hx[:, 0], 99.8)-np.percentile(hx[:, 0], .2))
                ixy = np.c_[np.percentile(X, .2)+(xy[:, 0]-np.percentile(hx[:, 0], .2))*s, Y.min()+(xy[:, 1]-hx[:, 1].min())*s]
        else: ixy = xy
        c = sample(im[..., :3].astype(np.float32), ixy).astype(float); ok = sample(al, ixy, cv2.INTER_NEAREST)[:, 0] > 0
        w = np.clip(rot_y(Ni, az)[:, 2]-.12, 0, 1)**3*vis*ok*gain
        if name == "body_front" and not hv.any():      # no separate head: paste the close-up inside the face oval
            Q = ixy@M[:, :2].T+M[:, 2]; kf = sample(fmask, ixy); c = c*(1-kf)+sample(view_rgba("face_front")[..., :3].astype(np.float32), Q)*kf; w = w*(1+20*kf[:, 0])
        if name == "head_left": w[frontal[idx]] = 0
        L = lab(c); pt = part[idx]; top_, leg = lab(np.array([[173, 168, 206.]]))[0], lab(np.array([[122, 116, 135.]]))[0]
        dt, dl = np.linalg.norm(L-top_, axis=1), np.linalg.norm(L-leg, axis=1)
        skin = (L[:, 1] > 4) & (L[:, 2] > 3)
        w[(pt == 1) & ((dl < dt) | skin | (dt > 35))] = 0; w[(pt == 2) & ~skin] = 0; w[(pt == 3) & (Pi[:, 1] < .40) & (Pi[:, 1] > .13) & ((dl > (13 if name == "body_left" else 24)) | skin)] = 0
        col[idx] += c*w[:, None]; wt[idx] += w
        if name == "head_front": frontal[idx] = (w > 0) & (Ni[:, 2] > .35)
        if not mir: direct[idx] |= w > 1e-4
    seen = wt > 1e-4; col[seen] /= wt[seen, None]; prov = np.where(direct, 1, np.where(seen, 2, 3))
    for p in np.unique(part):                          # fill only from the same body part
        u, s_ = np.where((part == p) & ~seen)[0], np.where((part == p) & seen)[0]
        if len(u) and len(s_):
            d, i = cKDTree(P[s_]).query(P[u], k=12, workers=-1); ww = 1/(d+1e-4); col[u] = (col[s_[i]]*ww[..., None]).sum(1)/ww.sum(1)[:, None]
    info["texel_provenance"] = {n: round(float((prov == j).mean()), 3) for j, n in ((1, "seen_in_view"), (2, "mirrored_right_side"), (3, "filled"))}
    tex = np.zeros((T, T, 3), np.uint8); tex[ty, tx] = np.clip(col, 0, 255); mask = np.zeros((T, T), np.uint8); mask[ty, tx] = 1
    for _ in range(8):                                 # bleed past chart borders
        dil = cv2.dilate(tex, np.ones((3, 3))); nm = cv2.dilate(mask, np.ones((3, 3))); new = (nm > 0) & (mask == 0); tex[new] = dil[new]; mask = nm
    pv = np.zeros((T, T), np.uint8); pv[ty, tx] = prov*80; cv2.imwrite(str(out/"provenance.png"), cv2.resize(pv, (1024, 1024), interpolation=cv2.INTER_NEAREST))
    cv2.imwrite(str(out/"basecolor.jpg"), tex[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    from PIL import Image
    mat = trimesh.visual.material.PBRMaterial(baseColorTexture=Image.open(out/"basecolor.jpg"), metallicFactor=0.0, roughnessFactor=0.8)
    trimesh.Trimesh(V2, F2, vertex_normals=nrm, process=False, visual=trimesh.visual.TextureVisuals(uv=np.c_[uv[:, 0], 1-uv[:, 1]], material=mat)).export(out/"character_static.glb", include_normals=True)
    info.update(final_faces=len(F2), final_vertices=len(V2), texture=T, glb_mb=round((out/"character_static.glb").stat().st_size/1e6, 2))
    (out/"mesh_report.json").write_text(json.dumps(info, indent=1)); print(json.dumps(info, indent=1))


if __name__ == "__main__": main()
