"""Stage 1: measure what the reference images support. Writes outputs/comparison/reference_analysis.json.

Usage: analyze_reference.py --models DIR   (DIR has yunet.onnx sface.onnx face_landmarker.task pose_heavy.task)
"""
import argparse, itertools, json
from pathlib import Path
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

ROOT = Path(__file__).resolve().parents[1]
GV = ROOT / "assets/generated_views"


def on_grey(p, bg=205):
    im = cv2.imread(str(p), cv2.IMREAD_UNCHANGED).astype(np.float32)
    if im.shape[2] == 3: return im.astype(np.uint8)
    a = im[..., 3:] / 255
    return (im[..., :3] * a + bg * (1 - a)).astype(np.uint8)


class FaceID:
    """YuNet + SFace. Same-person threshold published by OpenCV: cosine >= 0.363."""
    THRESH = 0.363
    def __init__(self, d):
        self.det = cv2.FaceDetectorYN.create(str(Path(d)/"yunet.onnx"), "", (320, 320), 0.6)
        self.rec = cv2.FaceRecognizerSF.create(str(Path(d)/"sface.onnx"), "")
    def embed(self, im):
        self.det.setInputSize(im.shape[1::-1])
        _, f = self.det.detect(im)
        if f is None: return None, None
        f = f[f[:, -1].argmax()]
        return self.rec.feature(self.rec.alignCrop(im, f)).ravel(), f
    @staticmethod
    def cos(a, b): return float(a @ b / np.linalg.norm(a) / np.linalg.norm(b))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--models", required=True); a = ap.parse_args()
    fid = FaceID(a.models)
    names = ["face_front", "face_three_quarter", "face_left", "body_front", "body_three_quarter"]
    emb, det = {}, {}
    for n in names:
        e, f = fid.embed(on_grey(GV/f"{n}.png"))
        det[n] = None if f is None else round(float(f[-1]), 3)
        if e is not None: emb[n] = e
    pairs = {f"{x}~{y}": round(fid.cos(emb[x], emb[y]), 3) for x, y in itertools.combinations(emb, 2)}

    fl = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=f"{a.models}/face_landmarker.task")))
    im = cv2.cvtColor(on_grey(GV/"face_front.png"), cv2.COLOR_BGR2RGB)
    r = fl.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=im))
    L = np.array([[p.x, p.y] for p in r.face_landmarks[0]])
    d = lambda i, j: float(np.linalg.norm(L[i]-L[j]))
    w = d(234, 454)
    face = dict(face_height_over_width=d(10, 152)/w, inner_eye_dist=d(133, 362)/w, left_eye_width=d(33, 133)/w,
                right_eye_width=d(362, 263)/w, nose_width=d(98, 327)/w, mouth_width=d(61, 291)/w,
                nose_base_to_chin=d(2, 152)/w, brow_to_nose_base=d(9, 2)/w)

    pl = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=f"{a.models}/pose_heavy.task")))
    body = {}
    for n in ("body_front", "body_back", "body_left"):
        im = cv2.imread(str(GV/f"{n}.png"), cv2.IMREAD_UNCHANGED)
        m = im[..., 3] > 127; ys = np.where(m.any(1))[0]; H = ys.max() - ys.min() + 1
        r = pl.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(on_grey(GV/f"{n}.png"), cv2.COLOR_BGR2RGB)))
        P = np.array([[p.x*im.shape[1], p.y*im.shape[0]] for p in r.pose_landmarks[0]])
        q = lambda i, j: round(float(np.linalg.norm(P[i]-P[j]) / H), 3)
        rel = lambda i, j: round(float(((P[i]+P[j])[1]/2 - ys.min()) / H), 3)
        body[n] = dict(shoulder_joint_width=q(11, 12), hip_joint_width=q(23, 24), upper_arm=q(11, 13), forearm=q(13, 15),
                       thigh=q(23, 25), shin=q(25, 27), shoulder_y=rel(11, 12), hip_y=rel(23, 24), knee_y=rel(25, 26), ankle_y=rel(27, 28))

    col = {}
    fr = cv2.cvtColor(cv2.imread(str(GV/"body_front.png"), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGB)
    for k, (y0, y1, x0, x1) in dict(top=(290, 350, 470, 550), leggings=(560, 660, 440, 490), shoes=(925, 945, 485, 505)).items():
        col[k] = "#%02x%02x%02x" % tuple(int(v) for v in np.median(fr[y0:y1, x0:x1].reshape(-1, 3), 0))
    out = dict(face_detector_score=det, view_identity_cosine=pairs, same_person_threshold=FaceID.THRESH,
               face_ratios_over_face_width={k: round(v, 3) for k, v in face.items()}, body_ratios_over_height=body, colours=col)
    p = ROOT/"outputs/comparison"; p.mkdir(parents=True, exist_ok=True)
    (p/"reference_analysis.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))


if __name__ == "__main__": main()
