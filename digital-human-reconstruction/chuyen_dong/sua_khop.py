"""Hinh sua khop (corrective morph): o goc gap lon, da/vai quanh vai va nach duoc giai lai thanh mat cong tron
   (tam mong song dieu hoa, phan xa khop giu nguyen), roi doi nguoc ve the dung va ghi thanh morph target thua.
   python chuyen_dong/sua_khop.py vao.glb ra.glb [anh.png]      Chay sau xuong_phu.py. Morph: vai_l, vai_r.
   Hong khong can morph: do thu thay xuong phu thigh_half da giu mong tron, con morph lam mong lech."""
import sys; vao, ra = sys.argv[1:3]; anh = sys.argv[3] if len(sys.argv) > 3 else None; sys.argv = ['x', vao, '-']; sys.path.insert(0, 'chuyen_dong')
from xem_vai import *
import scipy.sparse as sp; from scipy.sparse.linalg import splu
ss = lambda a, b_, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b_-a), 0, 1)); E = lambda s, *a: Ro.from_euler(s, a if len(a) > 1 else a[0], degrees=True)
HONG, VAI = 115, 88                                          # do gap tai do morph = 1
def nua(L, k, s): r = Ro.from_matrix(L[k+s]).as_rotvec(); L[k+'_half'+s] = Ro.from_rotvec(r/2).as_matrix(); return {k+'_half'+s: 1/np.cos(np.linalg.norm(r)/4)}
def the(khop, sides, m=1.):
    L, sc = {}, {}
    for s in sides:
        k = 1 if s == '_l' else -1
        if khop == 'hong': L['thigh'+s] = (E('z', k*8*m)*E('x', -HONG*m)).as_matrix(); L['calf'+s] = E('x', 100*m).as_matrix(); sc |= nua(L, 'thigh', s) | nua(L, 'calf', s)
        else: L['clavicle'+s] = E('z', k*22*m).as_matrix(); L['upperarm'+s] = E('z', k*VAI*m).as_matrix(); sc |= nua(L, 'upperarm', s)
    return L, sc
ip = [i for i, p in enumerate(parts) if p['n'] == 'than'][0]; p, a = parts[ip], sk_[ip]; V = np.c_[p['V'][:, 0], p['V'][:, 2], -p['V'][:, 1]].astype(float); jn, w = acc(a['JOINTS_0']), acc(a['WEIGHTS_0']); w = w/w.sum(1, keepdims=True); W = np.zeros((len(V), len(jt))); np.add.at(W, (np.arange(len(V))[:, None], jn.astype(int)), w)
prim = [J['meshes'][nd['mesh']]['primitives'][0] for nd in J['nodes'] if 'mesh' in nd][ip]; ia = J['accessors'][prim['indices']]; iv = J['bufferViews'][ia['bufferView']]; T = np.frombuffer(B, '<u4' if ia['componentType'] == 5125 else '<u2', ia['count'], iv.get('byteOffset', 0)+ia.get('byteOffset', 0)).reshape(-1, 3).astype(int)
_, i0, inv = np.unique(np.round(V*1e5).astype(int), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); n = len(i0); G = inv[T]; v = V[i0]; G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]
I_, J_, C = [], [], []
for k in range(3): i, j, o = G[:, k], G[:, (k+1) % 3], G[:, (k+2) % 3]; x, y = v[i]-v[o], v[j]-v[o]; c = np.clip((x*y).sum(1)/np.maximum(np.linalg.norm(np.cross(x, y), axis=1), 1e-12), .05, 5); I_ += [i, j]; J_ += [j, i]; C += [c, c]
A_ = sp.coo_matrix((np.concatenate(C), (np.concatenate(I_), np.concatenate(J_))), (n, n)).tocsr(); D = np.maximum(np.asarray(A_.sum(1)).ravel(), 1e-9); LP = sp.eye(n)-sp.diags(1/D)@A_
def lbs(L, sc):
    R, P = {}, {}
    def f(i):
        if i not in P: q = pj[i]; Rp, Pp = f(q) if q >= 0 else (np.eye(3), np.zeros(3)); P[i] = Pp+Rp@(H[i]-(H[q] if q >= 0 else 0)); R[i] = Rp@L.get(nm[i], np.eye(3))*sc.get(nm[i], 1)
        return R[i], P[i]
    Q = [f(i) for i in range(len(jt))]; M = np.einsum('vj,jab->vab', W, np.stack([q[0] for q in Q])); t = W@np.stack([q[1]-q[0]@h for q, h in zip(Q, H)]); return M, t
def giai(khop, s):
    k = 1 if s == '_l' else -1; L, sc = the(khop, [s]); M, t = lbs(L, sc); X = (np.einsum('vab,vb->va', M, V)+t)[i0]
    h = H[nm.index('upperarm'+s)]; d = np.linalg.norm((v-h-[k*-.005, -.055, 0])/[1, 1.35, 1.2], axis=1); m = ss(.12, .06, d)*(.55+.45*ss(1.30, 1.25, v[:, 1])); al = 4e-4
    w_ = np.exp(np.log(al)*m); w_[m <= 0] = 1e3; S = LP.T@LP+sp.diags(w_); Y = splu(S.tocsc()).solve(w_[:, None]*X); DX = (Y-X)[inv]; d0 = np.linalg.solve(M, DX[..., None])[..., 0]; d0[np.linalg.norm(d0, axis=1) < 2e-4] = 0; print(khop+s, 'dinh sua', int((np.abs(d0).sum(1) > 0).sum()), 'lech max mm', round(np.linalg.norm(DX, axis=1).max()*1e3, 1)); return d0
DL = {k+s: giai(k, s) for k in ('vai',) for s in ('_l', '_r')}
if anh:
    im = []
    for khop, m, goc in (('vai', 1, 0), ('vai', 1, 180), ('vai', .5, 0), ('vai', .75, 40)):
        for co in (0, 1):
            o = [dict(q) for q in parts]; d = (DL[khop+'_l']+DL[khop+'_r'])*m**1.5*co; o[ip]['V'] = o[ip]['V']+np.c_[d[:, 0], -d[:, 2], d[:, 1]]; parts_, parts[:] = parts[:], o; q = [x for x in pose(*the(khop, ['_l', '_r'], m)) if x['n'] != 'soi']; parts[:] = parts_; c, s_ = np.cos(np.radians(goc)), np.sin(np.radians(goc)); z = .88 if khop == 'hong' else 1.24
            im.append(draw(q, lambda U: (np.c_[(U[:, 0]*c+U[:, 1]*s_)/.0013+250, 250-(U[:, 2]-z)/.0013], -U[:, 0]*s_+U[:, 1]*c), (500, 500))[0])
    cv2.imwrite(anh, np.vstack([np.hstack(im[::2]), np.hstack(im[1::2])]))
# ---- ghi morph thua (sparse accessor)
BB = bytearray(B[:J['buffers'][0]['byteLength']]); tg = []
def bv(x): BB.extend(b'\0'*(-len(BB) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=len(BB), byteLength=len(x))); BB.extend(x); return len(J['bufferViews'])-1
for k, d in DL.items(): i = np.flatnonzero(np.abs(d).sum(1) > 0); d = d.astype('<f4'); J['accessors'].append(dict(componentType=5126, count=len(V), type='VEC3', min=np.minimum(d.min(0), 0).tolist(), max=np.maximum(d.max(0), 0).tolist(), sparse=dict(count=len(i), indices=dict(bufferView=bv(i.astype('<u4').tobytes()), componentType=5125), values=dict(bufferView=bv(d[i].tobytes()))))); tg.append(dict(POSITION=len(J['accessors'])-1))
prim['targets'] = tg; me = [m for m in J['meshes'] if m['primitives'][0] is prim][0]; me['weights'] = [0]*len(DL); me['extras'] = dict(me.get('extras', {}), targetNames=list(DL)); J['buffers'][0]['byteLength'] = len(BB); js = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); js += b' '*(-len(js) % 4); BB.extend(b'\0'*(-len(BB) % 4)); J['buffers'][0]['byteLength'] = len(BB)
open(ra, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(js)+len(BB))+struct.pack('<I4s', len(js), b'JSON')+js+struct.pack('<I4s', len(BB), b'BIN\0')+bytes(BB)); print('MB', round(len(BB)/1e6, 2))
