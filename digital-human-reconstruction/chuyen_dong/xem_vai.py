"""Ve GLB o tu the gio tay de soi vai, nach.  python chuyen_dong/xem_vai.py glb anh.png goc1 goc2 ..."""
import sys, os, json, struct, numpy as np, cv2; sys.path[:0] = ['kiem', 'chuyen_dong']; os.environ.setdefault('B_WORK', '.')
from kiem import load, draw
from scipy.spatial.transform import Rotation as Ro
g = sys.argv[1]; b = open(g, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20+n]); B = b[28+n:]; CT = {5126: '<f4', 5123: '<u2'}; NC = {'VEC4': 4, 'MAT4': 16}
def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; return np.frombuffer(B, CT[a['componentType']], a['count']*NC[a['type']], v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(a['count'], -1)
sk = J['skins'][0]; jt = sk['joints']; nm = [J['nodes'][i]['name'] for i in jt]; H = -acc(sk['inverseBindMatrices']).reshape(-1, 4, 4)[:, 3, :3].astype(float); par = {c: i for i, x in enumerate(J['nodes']) for c in x.get('children', [])}; pj = [jt.index(par[i]) if par.get(i) in jt else -1 for i in jt]
sk_ = [J['meshes'][nd['mesh']]['primitives'][0]['attributes'] for nd in J['nodes'] if 'mesh' in nd]; parts = load(g)
def pose(L, sc={}):
    R, P = {}, {}
    def f(i):
        if i not in P: p = pj[i]; Rp, Pp = f(p) if p >= 0 else (np.eye(3), np.zeros(3)); P[i] = Pp+Rp@(H[i]-(H[p] if p >= 0 else 0)); R[i] = Rp@L.get(nm[i], np.eye(3))*sc.get(nm[i], 1)
        return R[i], P[i]
    A = [f(i) for i in range(len(jt))]; o = []
    for p, a in zip(parts, sk_):
        V = np.c_[p['V'][:, 0], p['V'][:, 2], -p['V'][:, 1]]; X = np.zeros_like(V); jn, w = acc(a['JOINTS_0']), acc(a['WEIGHTS_0'])
        for k in range(4):
            for i in np.unique(jn[:, k]): s = (jn[:, k] == i) & (w[:, k] > 0); X[s] += w[s, k:k+1]*((V[s]-H[i])@A[i][0].T+A[i][1])
        o.append({**p, 'V': np.c_[X[:, 0], -X[:, 2], X[:, 1]]})
    return o
if __name__ == '__main__':
    im = []
    for goc in map(float, sys.argv[3:]):
        c = min(max(goc-30, 0)*.3, 30); L = {}; sc = {}
        for s, k in (('_l', 1), ('_r', -1)):
            L['clavicle'+s] = Ro.from_euler('z', k*c, degrees=True).as_matrix(); a = goc-c; L['upperarm'+s] = Ro.from_euler('z', k*a, degrees=True).as_matrix(); L['upperarm_half'+s] = Ro.from_euler('z', k*a/2, degrees=True).as_matrix(); sc['upperarm_half'+s] = 1/np.cos(np.radians(a)/4)
        q = [p for p in pose(L, sc) if p['n'] not in ('soi',)]
        for f in (1, -1): im.append(draw(q, lambda V: (np.c_[f*V[:, 0]/.0011+330, 330-(V[:, 2]-1.28)/.0011], f*V[:, 1]), (660, 660))[0])
    cv2.imwrite(sys.argv[2], np.vstack([np.hstack(im[::2]), np.hstack(im[1::2])]))
