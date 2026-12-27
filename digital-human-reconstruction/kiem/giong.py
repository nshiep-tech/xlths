"""Do giong khuon mat on dinh hon: trung binh SFace qua 25 bien the nho (thu phong, xoay, lam mo), kem do lech chuan.  python kiem/giong.py a.glb b.glb ..."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
from kiem import *
fd = cv2.FaceDetectorYN.create(os.environ['YUNET'], '', (1254, 1254), .5); fr = cv2.FaceRecognizerSF.create(os.environ['SFACE'], '')
def dac(q): return fr.feature(fr.alignCrop(q, fd.detect(q)[1][0]))
def bt(q): 
    for s in (.6, .75, .9, 1., 1.1):
        for a in (-4, -2, 0, 2, 4): yield cv2.warpAffine(cv2.GaussianBlur(q, (0, 0), max(.3, .45/s)), cv2.getRotationMatrix2D((627, 600), a, s), (1254, 1254), borderValue=(225, 222, 220))
R = {v: [dac(q) for q in bt(ref[v])] for v in ('front', 'quarter')}
for f in sys.argv[1:]:
    P = load(f); o = []
    for v in R: I = cv2.resize(draw(P, lambda V: (lambda P, d: (P*3+1, d))(*proj(V, PO[v])), (3762, 3762))[0], (1254, 1254), interpolation=cv2.INTER_AREA); x = [fr.match(a, dac(q), 0) for a, q in zip(R[v], bt(I))]; o.append(f'{v} {np.mean(x):.3f} +- {np.std(x):.3f}')
    print('GIONG', os.path.basename(f), ' | '.join(o), flush=True)
