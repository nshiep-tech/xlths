"""Joint positions for rigging: x,y from MediaPipe Pose on body_front, depth from the mesh itself.
Usage: estimate_joints.py MODEL.glb OUT.json --models DIR"""
import argparse, json, sys
from pathlib import Path
import cv2
import numpy as np
import trimesh
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[1]/"pipelines")]
from analyze_reference import on_grey
from meshlib import GV, N, FRAC, x_mid
ap = argparse.ArgumentParser(); ap.add_argument("glb"); ap.add_argument("out"); ap.add_argument("--models", required=True); a = ap.parse_args()
V = np.asarray(trimesh.load(a.glb, force="mesh").vertices); xm = x_mid(V, 0)
pl = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path=f"{a.models}/pose_heavy.task")))
r = pl.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(on_grey(GV/"body_front.png"), cv2.COLOR_BGR2RGB)))
P = np.array([[(p.x*N-N/2)/(N*FRAC)+xm, .5-(p.y*N-N/2)/(N*FRAC)] for p in r.pose_landmarks[0]])
def j(xy, rad=.03):
    d = np.linalg.norm(V[:, :2]-xy, axis=1); s = V[d < max(rad, d.min()+.005)]
    return [float(xy[0]), float(xy[1]), float((s[:, 2].min()+s[:, 2].max())/2)]
mid = lambda i, k: (P[i]+P[k])/2
hip, sh = mid(23, 24), mid(11, 12); J = dict(hips=j(hip), spine=j(hip+(sh-hip)*.35), chest=j(hip+(sh-hip)*.68), neck=j(sh+[0, .022], .02))
J["head"] = j(np.array([sh[0], P[[7, 8], 1].mean()-.03]), .02); J["head_top"] = [J["head"][0], 1.0, J["head"][2]]
for s, o in (("L", 0), ("R", 1)):
    J.update({f"shoulder_{s}": j(P[11+o], .02), f"elbow_{s}": j(P[13+o], .02), f"wrist_{s}": j(P[15+o], .015), f"hand_{s}": j(P[19+o], .015),
              f"hip_{s}": j(P[23+o]), f"knee_{s}": j(P[25+o], .025), f"ankle_{s}": j(P[27+o], .02)})
    w, h = np.array(J[f"wrist_{s}"]), np.array(J[f"hand_{s}"]); J[f"hand_{s}"] = (w+(h-w)*1.7).tolist()   # reach the fingertips
    an = J[f"ankle_{s}"]; f = V[(abs(V[:, 0]-an[0]) < .03) & (V[:, 1] < .04)]
    J[f"toe_{s}"] = [an[0], .015, float(f[:, 2].max()-.03)]
Path(a.out).write_text(json.dumps(J, indent=1)); print({k: np.round(v, 3).tolist() for k, v in J.items()})
