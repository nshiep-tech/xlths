"""Kiem cheo may cham bang PyTorch3D (Meta, BSD): dung bong dang bang bo dung hinh cua ho, so voi anh mau va voi kiem.py.
   python kiem/kiem_p3d.py viewer_nguoi/nguoi.glb truoc|trai|sau   (phan than va giay, khong tinh dau; anh thu nho 1/4 de chay nhanh)"""
import sys, numpy as np, torch
from pytorch3d.structures import Meshes
from pytorch3d.renderer.mesh import rasterize_meshes
from kiem import load, draw
from than import MK, CX, SX, S as s, z2r
parts = load(sys.argv[1])
N = 313; torch.set_num_threads(1)
for v in sys.argv[2:] or ('truoc', 'trai', 'sau'):
    w = MK[v].shape[1]; cx = dict(truoc=CX['truoc'], sau=CX['sau']-823, trai=SX-491)[v]
    f = dict(truoc=lambda V: (V[:, 0], V[:, 1]), sau=lambda V: (-V[:, 0], -V[:, 1]), trai=lambda V: (V[:, 1], -V[:, 0]))[v]
    cam = lambda V: (np.c_[f(V)[0]/s+cx, z2r(V[:, 2], v)], f(V)[1])
    q = [p for p in parts if p['n'] in ('than', 'giay_l', 'giay_r')]; P = [cam(p['V']) for p in q]; o = np.cumsum([0]+[len(p['V']) for p in q])
    X = np.vstack([np.c_[1-2*(a[:, 0]+.5)/1252, 1-2*(a[:, 1]+.5)/1252, d+5] for a, d in P]); T = np.vstack([p['T']+k for p, k in zip(q, o)])
    m = Meshes([torch.tensor(X, dtype=torch.float32)], [torch.tensor(T)]); idx = rasterize_meshes(m, N, 0., 1, bin_size=0)[0][0, ..., 0].numpy() >= 0; idx = np.kron(idx, np.ones((4, 4), bool)); idx = np.pad(idx, ((0, 2), (0, 2)))[:, :w]
    b = np.zeros_like(idx); b[255:1185] = 1; A, C, F = idx & b, (draw(q, cam, (1254, w))[1] > 0) & b, MK[v] & b; iou = lambda x, y: (x & y).sum()/(x | y).sum()
    print(v, 'PyTorch3D/anh=%.3f kiem.py/anh=%.3f PyTorch3D/kiem.py=%.4f' % (iou(A, F), iou(C, F), iou(A, C)))
