"""Stage 5: score renders against the references. Writes outputs/comparison/quality.json and board.png.
Usage: quality_check.py RENDER_DIR CLAY_DIR --models DIR [--glb FILE]
"""
import argparse, json, sys
from pathlib import Path
import cv2
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
from analyze_reference import FaceID, GV, on_grey

ap = argparse.ArgumentParser(); ap.add_argument("renders"); ap.add_argument("clay"); ap.add_argument("--models", required=True); ap.add_argument("--glb")
a = ap.parse_args(); R = Path(a.renders); C = Path(a.clay)
out = ROOT/"outputs/comparison"; out.mkdir(parents=True, exist_ok=True)
rd = lambda p: cv2.imread(str(p), cv2.IMREAD_UNCHANGED)

def centred(im, S=768):
    al = im[..., 3] > 127; ys, xs = np.where(al); s = .9*S/(ys.max()-ys.min()+1)
    M = np.float32([[s, 0, S/2-s*(xs.min()+xs.max())/2], [0, s, S/2-s*(ys.min()+ys.max())/2]])
    return cv2.warpAffine(im, M, (S, S), flags=cv2.INTER_AREA)

pairs = {"front": "body_front", "left_profile": "body_left", "back": "body_back"}
q = dict(geometry={}, colour_deltaE={}, identity={})
for r, g in pairs.items():
    A, B = centred(rd(R/f"{r}.png")), centred(rd(GV/f"{g}.png"))
    x, y = A[..., 3] > 127, B[..., 3] > 127
    q["geometry"][r] = dict(silhouette_iou=round(float((x & y).sum()/(x | y).sum()), 3))
    k = x & y
    la, lb = (cv2.cvtColor(i[..., :3].astype(np.float32)/255, cv2.COLOR_BGR2LAB) for i in (A, B))
    q["colour_deltaE"][r] = round(float(np.median(np.linalg.norm(la-lb, axis=2)[k])), 1)
fid = FaceID(a.models)
ref, _ = fid.embed(on_grey(GV/"face_front.png"))
for n in ("face_closeup", "front_left_45", "front_right_45"):
    im = on_grey(R/f"{n}.png")
    if n != "face_closeup":                      # crop the head and enlarge
        al = rd(R/f"{n}.png")[..., 3] > 127; ys, xs = np.where(al); t = ys.min(); h = ys.max()-t; cx = int(xs[ys < t+h*.12].mean()); w = int(h*.1)
        im = cv2.resize(im[max(t-10, 0):t+2*w-10, cx-w:cx+w], (512, 512), interpolation=cv2.INTER_CUBIC)
    e, f = fid.embed(im)
    q["identity"][n] = dict(face_detected=f is not None, cosine_to_face_front=None if e is None else round(fid.cos(ref, e), 3))
e, f = fid.embed(on_grey(C/"face_closeup.png"))
q["identity"]["clay_face_no_texture"] = dict(face_detected=f is not None, cosine_to_face_front=None if e is None else round(fid.cos(ref, e), 3))
q["identity"]["baseline_body_front_vs_face_front"] = round(fid.cos(ref, fid.embed(on_grey(GV/"body_front.png"))[0]), 3)
q["identity"]["threshold"] = FaceID.THRESH
q["caveat"] = "Reference views are AI-generated. face_identity_original.png is missing, so identity against the original was NOT measured. The face texture is projected from face_front, so a high face_closeup score mostly reflects that projection; see the clay score for shape alone."
(out/"quality.json").write_text(json.dumps(q, indent=1)); print(json.dumps(q, indent=1))

T = 360; rows = []
def tile(im, label, w=T, h=T*3//2):
    if im.shape[2] == 4:
        al = im[..., 3:]/255.; im = (im[..., :3]*al+240*(1-al)).astype(np.uint8)
    s = max(w/im.shape[1], h/im.shape[0]); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    y, x = (im.shape[0]-h)//2, (im.shape[1]-w)//2; im = im[y:y+h, x:x+w].copy()
    cv2.putText(im, label, (10, 26), cv2.FONT_HERSHEY_SIMPLEX, .6, (60, 40, 40), 1, cv2.LINE_AA); return im
order = ["front", "front_left_45", "left_profile", "back", "front_right_45", "right_profile", "face_closeup"]
refs = {"front": "body_front", "front_left_45": "body_three_quarter", "left_profile": "body_left", "back": "body_back", "face_closeup": "face_front"}
blank = np.full((T*3//2, T, 3), 240, np.uint8)
rows.append(np.hstack([tile(rd(GV/f"{refs[o]}.png"), "REF (AI image)") if o in refs else tile(blank.copy(), "no reference") for o in order]))
rows.append(np.hstack([tile(rd(R/f"{o}.png"), "3D "+o) for o in order]))
rows.append(np.hstack([tile(rd(C/f"{o}.png"), "shape only") for o in order]))
cv2.imwrite(str(out/"board.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
