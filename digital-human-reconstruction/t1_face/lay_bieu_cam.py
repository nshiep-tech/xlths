"""Doi 53 hinh bieu cam FACS cua ICT-FaceKit Light (MIT, USC-ICT) thanh do lech theo dinh, ghi gon vao bieu_cam.npz.
   python t1_face/lay_bieu_cam.py <thu muc obj> <bieu_cam.npz>
   Don vi luu: 1/200 mm (int16), thua: <ten>_i chi so dinh, <ten>_d do lech. Doc bang doc()."""
import sys, os, glob, numpy as np
NHO = .02                                                    # mm, nho hon thi bo
def obj(p): v = np.array([l.split()[1:4] for l in open(p) if l.startswith('v ')], float); return np.c_[v[:, 0], -v[:, 2], v[:, 1]]*10
def doc(p):
    """-> {ten: mang (so dinh, 3) met}"""
    q = np.load(p); n = int(q['so_dinh']); o = {}
    for k in q.files:
        if k.endswith('_i'): d = np.zeros((n, 3)); d[q[k]] = q[k[:-2]+'_d']/2e5; o[k[:-2]] = d
    return o
if __name__ == '__main__':
    X = obj(sys.argv[1]+'/generic_neutral_mesh.obj'); out = dict(so_dinh=len(X))
    for f in sorted(glob.glob(sys.argv[1]+'/*.obj')):
        k = os.path.basename(f)[:-4]
        if k == 'generic_neutral_mesh': continue
        d = obj(f)-X; i = np.where(np.linalg.norm(d, axis=1) > NHO)[0]; out[k+'_i'] = i.astype(np.uint16); out[k+'_d'] = np.round(d[i]*200).astype(np.int16); print(k, len(i), round(float(np.linalg.norm(d, axis=1).max()), 1), 'mm')
    np.savez_compressed(sys.argv[2], **out)
