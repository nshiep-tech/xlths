"""Gom du lieu cho bai tinh chinh: luoi, xuong, 3 bong dang va vien canh tay trong anh.  python tinh_chinh/du_lieu.py ra.npz"""
import sys, os; sys.path.insert(0, 'body')
from than import *
V, H, W = (np.load(W_+'/than.npz')[k] for k in 'VHW'); F = z_['F'][body[z_['F']].all(1)]; T = tris(F); u = np.unique(T); m = -np.ones(len(V), int); m[u] = np.arange(len(u)); LB = cv2.cvtColor(cv2.GaussianBlur(IMG, (0, 0), 1), cv2.COLOR_BGR2LAB).astype(float); da = (LB[..., 2] >= 122) & ((LB[..., 0] > 165) | (LB[..., 2] > 131)); D = {}
for k in X0: D['m_'+k] = MK[k]
q = slice(491, 491+MK['trai'].shape[1]); s = (da[:, q] & MK['trai']).astype(np.uint8); s[:400] = 0; s[735:] = 0; s[:, :146] = 0; s = cv2.morphologyEx(s, cv2.MORPH_OPEN, np.ones((3, 3))); n, lb, st, _ = cv2.connectedComponentsWithStats(s); i = 1+st[1:, 4].argmax(); D['tay_trai'] = cv2.morphologyEx((lb == i).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5))) > 0; print('tay nghieng', st[i])
np.savez_compressed(sys.argv[1], V=V[u].astype(np.float32), H=H.astype(np.float32), W=W[u].astype(np.float32), T=m[T].astype(np.int32), goc=u, par=par, names=np.array(names), **{'R_'+k: np.array(ROWS[k], np.float32) for k in ROWS}, C=np.array([CX['truoc'], CX['sau']-823, SX-491, S, FLOOR], np.float32), **D); cv2.imwrite(W_+'/tay_trai.png', np.hstack([IMG[380:740, q], np.repeat(D['tay_trai'][380:740, :, None]*255, 3, 2).astype(np.uint8)]))
