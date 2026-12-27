"""Them xuong phu vao GLB, khong doi mat, toc, dang, mau. Chay sau body/xuat.py.
   python chuyen_dong/xuong_phu.py viewer_nguoi/nguoi.glb ra.glb
   - <khop>_half: nam dung khop, quay nua goc cua khop con, giu be day khi gap (khuyu, goi, hong, vai, co tay, co chan).
   - lowerarm_twist: quay theo phan van cua ban tay.  - eye_l/eye_r: mat nhin theo vat.
   Trinh dieu khien (chuyen_dong/xuong.js) phai cap nhat cac xuong nay moi khung hinh."""
import sys, json, struct, numpy as np
b = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20+n]); B = bytearray(b[28+n:])
CT = {5126: '<f4', 5125: '<u4', 5123: '<u2'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; return np.frombuffer(bytes(B), CT[a['componentType']], a['count']*NC[a['type']], v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(a['count'], -1).copy()
def put(i, X):
    """ghi de cung kich thuoc"""
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; d = X.astype(CT[a['componentType']]).tobytes(); o = v.get('byteOffset', 0)+a.get('byteOffset', 0); B[o:o+len(d)] = d
sk = J['skins'][0]; jt = sk['joints']; nm = [J['nodes'][i]['name'] for i in jt]; assert not any(k.endswith('_half_l') for k in nm), 'da co xuong phu'
H = -acc(sk['inverseBindMatrices']).reshape(-1, 4, 4)[:, 3, :3]; ix = {k: i for i, k in enumerate(nm)}
new = []                                                   # ten, cha, vi tri
for s in ('_l', '_r'):
    for k, p in (('lowerarm', 'upperarm'), ('calf', 'thigh'), ('thigh', 'pelvis'), ('upperarm', 'clavicle')): new.append((k+'_half'+s, p+(s if p != 'pelvis' else ''), H[ix[k+s]]))
    new.append(('lowerarm_twist'+s, 'lowerarm'+s, H[ix['lowerarm'+s]]*.5+H[ix['hand'+s]]*.5))
eye = {}
for nd in J['nodes']:
    if 'mesh' in nd and J['meshes'][nd['mesh']]['name'].startswith('mat_cau'):
        P = acc(J['meshes'][nd['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float); A = np.c_[2*P, np.ones(len(P))]; c = np.linalg.lstsq(A, (P**2).sum(1), rcond=None)[0][:3]; s = '_l' if c[0] > 0 else '_r'; eye[nd['mesh']] = 'eye'+s; new.append(('eye'+s, 'head', c)); print('mat', s, c.round(4), 'ban kinh mm', round(float(np.linalg.norm(P-c, axis=1).mean()*1e3), 1))
for k, p, c in new: ix[k] = len(nm); nm.append(k); J['nodes'].append(dict(name=k, translation=(c-H[ix[p]]).tolist())); J['nodes'][jt[ix[p]]].setdefault('children', []).append(len(J['nodes'])-1); jt.append(len(J['nodes'])-1); H = np.vstack([H, c])
ss = lambda a, b_, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b_-a), 0, 1))
import scipy.sparse as sp; from scipy.sparse.linalg import splu
def lan(V, T, W, m, L):
    """khuech tan trong so tren be mat, ban kinh L met, chi trong vung mat na m"""
    _, i0, inv = np.unique(np.round(V*1e5).astype(int), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); G = inv[T]; v = V[i0]; n = len(v); e = np.vstack([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]); e = e[e[:, 0] != e[:, 1]]; g = 1/np.maximum(np.linalg.norm(v[e[:, 0]]-v[e[:, 1]], axis=1), 1e-4)**2; A = sp.coo_matrix((np.r_[g, g], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); d = np.asarray(A.sum(1)).ravel(); cn = np.asarray((A > 0).sum(1)).ravel(); A = sp.diags(4/cn)@A
    X = splu((sp.eye(n)+sp.diags(m[i0]*L*L/4)@(sp.diags(np.asarray(A.sum(1)).ravel())-A)).tocsc()).solve(W[i0]); return X[inv]
for nd in J['nodes']:
    if 'mesh' not in nd: continue
    A = J['meshes'][nd['mesh']]['primitives'][0]['attributes']; V = acc(A['POSITION']); j, w = acc(A['JOINTS_0']).astype(int), acc(A['WEIGHTS_0']); W = np.zeros((len(V), len(nm))); np.add.at(W, (np.arange(len(V))[:, None], j), w)
    if nd['mesh'] in eye: W[:] = 0; W[:, ix[eye[nd['mesh']]]] = 1
    if J['meshes'][nd['mesh']]['name'] == 'than':          # day quan: trong so hong -> dui chuyen dan, khong con khe vuong khi squat
        XR = float(__import__('os').environ.get('XR', .17)); T = acc(J['meshes'][nd['mesh']]['primitives'][0]['indices']).reshape(-1, 3).astype(int); y0 = H[ix['thigh_l']][1]; m = ss(XR, .4*XR, np.abs(V[:, 0]))*ss(y0-.24, y0-.15, V[:, 1])*ss(y0+.10, y0+.02, V[:, 1]); W = lan(V, T, W, m, float(__import__('os').environ.get('LAN', .2)))
    for s in ('_l', '_r'):                                 # suon duoi nach theo than, khong theo tay (bot mang keo khi gio tay)
        q = W[:, ix['upperarm'+s]]; than_ = W[:, [ix[k_] for k_ in ('spine_01', 'spine_02', 'spine_03', 'clavicle'+s)]].sum(1); k = q*(1-(1-ss(.1, .8, q))*ss(1.27, 1.20, V[:, 1])*(than_ > .02)); W[:, ix['spine_03']] += q-k; W[:, ix['upperarm'+s]] = k
    for s in ('_l', '_r'):
        d = H[ix['hand'+s]]-H[ix['lowerarm'+s]]; t = ((V-H[ix['lowerarm'+s]])@d)/(d@d); k = ss(.25, .95, t)*W[:, ix['lowerarm'+s]]; W[:, ix['lowerarm_twist'+s]] += k; W[:, ix['lowerarm'+s]] -= k     # van tang dan ve co tay
        for c, p in (('lowerarm', 'upperarm'), ('calf', 'thigh'), ('thigh', 'pelvis'), ('upperarm', 'clavicle')):
            cs, ps, h = c+s, p+(s if p != 'pelvis' else ''), c+'_half'+s; a_, b_ = W[:, ix[ps]], W[:, ix[cs]]; m = np.minimum(a_, b_)*(1.0 if c in ('lowerarm', 'calf') else .9); W[:, ix[h]] += 2*m; W[:, ix[ps]] -= m; W[:, ix[cs]] -= m
    o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w = np.maximum(w, 0); w /= w.sum(1, keepdims=True); put(A['JOINTS_0'], o); put(A['WEIGHTS_0'], w)
ib = np.tile(np.eye(4, dtype='<f4'), (len(nm), 1, 1)); ib[:, 3, :3] = -H; B.extend(b'\0'*(-len(B) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=ib.nbytes)); B.extend(ib.astype('<f4').tobytes()); J['accessors'].append(dict(bufferView=len(J['bufferViews'])-1, componentType=5126, count=len(nm), type='MAT4')); sk['inverseBindMatrices'] = len(J['accessors'])-1; J['buffers'][0]['byteLength'] = len(B)
js = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); js += b' '*(-len(js) % 4); B.extend(b'\0'*(-len(B) % 4))
open(sys.argv[2], 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(js)+len(B))+struct.pack('<I4s', len(js), b'JSON')+js+struct.pack('<I4s', len(B), b'BIN\0')+bytes(B)); print('xuong', len(nm), 'MB', round(len(B)/1e6, 2))
