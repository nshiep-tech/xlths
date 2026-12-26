"""Stage 6: head-only inputs from the close-ups, cut at the same neck level (chin + 12% of head height)."""
import json
from pathlib import Path
import cv2
GV = Path(__file__).resolve().parents[1]/"assets/generated_views"
# chin rows read off the prepared 1024 canvases
CHIN = {"face_front": 781, "face_left": 678}
rep = {}
for n, chin in CHIN.items():
    im = cv2.imread(str(GV/f"{n}.png"), cv2.IMREAD_UNCHANGED); top = int((im[..., 3] > 127).any(1).argmax())
    cut = int(chin+.12*(chin-top)); im[cut:, :, 3] = 0
    cv2.imwrite(str(GV/n.replace("face", "head")) + ".png", im); rep[n] = dict(top=top, chin=chin, cut=cut)
(GV/"head_report.json").write_text(json.dumps(rep)); print(rep)
