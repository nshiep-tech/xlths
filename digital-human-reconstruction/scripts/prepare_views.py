"""Stage 2: crop the reference sheet, cut out the background, normalise scale.

Never writes to assets/reference. Writes assets/generated_views/*.png and views_report.json.
Usage: prepare_views.py --matting-model isnet-general-use.onnx
"""
import argparse, hashlib, json
from pathlib import Path
import cv2
import numpy as np
import onnxruntime as ort

ROOT = Path(__file__).resolve().parents[1]


def matte(sess, rgb):
    """ISNet foreground alpha in [0,1] at the input resolution."""
    h, w = rgb.shape[:2]
    side = max(h, w)
    sq = np.full((side, side, 3), 200, np.uint8)
    y, x = (side - h) // 2, (side - w) // 2
    sq[y:y+h, x:x+w] = rgb
    t = cv2.resize(sq, (1024, 1024), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    t = (t / max(t.max(), 1e-6) - 0.5).transpose(2, 0, 1)[None]
    a = sess.run(None, {sess.get_inputs()[0].name: t})[0][0, 0]
    a = (a - a.min()) / (a.max() - a.min() + 1e-6)
    return cv2.resize(a, (side, side), interpolation=cv2.INTER_AREA)[y:y+h, x:x+w]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--matting-model", required=True)
    args = ap.parse_args()
    cfg = json.loads((ROOT / "configs/views.json").read_text())
    src = ROOT / cfg["source"]
    sheet = cv2.cvtColor(cv2.imread(str(src)), cv2.COLOR_BGR2RGB)
    sess = ort.InferenceSession(args.matting_model, providers=["CPUExecutionProvider"])
    out = ROOT / "assets/generated_views"
    out.mkdir(parents=True, exist_ok=True)
    N = cfg["canvas"]
    rep = {"source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(), "views": {}}
    for name, v in cfg["views"].items():
        x0, y0, x1, y1 = v["box"]
        rgb = sheet[y0:y1, x0:x1]
        a = matte(sess, rgb)
        n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.5).astype(np.uint8))
        keep = lab == 1 + st[1:, cv2.CC_STAT_AREA].argmax()
        a = a * cv2.dilate(keep.astype(np.uint8), np.ones((5, 5)))
        ys, xs = np.where(a > 0.5)
        top, bot, left, right = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        ph, pw = int(bot - top), int(right - left)
        # Bodies share one height so all views agree in scale; faces just fit the canvas.
        s = N * cfg["body_height_frac"] / (ph if v["kind"] == "body" else max(ph, pw))
        cx, cy = (left + right) / 2, (top + bot) / 2
        M = np.float32([[s, 0, N/2 - s*cx], [0, s, N/2 - s*cy]])
        rgba = np.dstack([rgb, (a * 255).astype(np.uint8)])
        o = cv2.warpAffine(rgba, M, (N, N), flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255, 0))
        cv2.imwrite(str(out / f"{name}.png"), cv2.cvtColor(o, cv2.COLOR_RGBA2BGRA))
        rep["views"][name] = dict(azimuth=v["azimuth"], kind=v["kind"], origin="ai_generated",
                                  native_subject_px=[pw, ph], upscale=round(float(s), 3),
                                  touches_crop_edge=bool(top == 0 or left == 0 or bot == rgb.shape[0] or right == rgb.shape[1]))
        print(name, rep["views"][name])
    (out / "views_report.json").write_text(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
