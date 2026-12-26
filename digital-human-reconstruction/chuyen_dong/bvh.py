"""Doc BVH (CMU mocap) va chuyen sang bo xuong cua nhan vat. Goc xoay khop nghi cua nhan vat bang 0."""
import numpy as np, json, struct
from scipy.spatial.transform import Rotation as Ro
def doc(p):
    L = open(p).read().split('\n'); nm, pa, of, ch, st, i = [], [], [], [], [], 0; end = False
    while not L[i].startswith('MOTION'):
        t = L[i].split(); i += 1
        if not t: continue
        if t[0] in ('ROOT', 'JOINT'): nm.append(t[1]); pa.append(st[-1] if st else -1); st.append(len(nm)-1); of.append(None); ch.append([])
        elif t[0] == 'End': nm.append(nm[st[-1]]+'_end'); pa.append(st[-1]); st.append(len(nm)-1); of.append(None); ch.append([])
        elif t[0] == 'OFFSET': of[st[-1]] = [float(x) for x in t[1:4]]
        elif t[0] == 'CHANNELS': ch[st[-1]] = t[2:]
        elif t[0] == '}': st.pop()
    n = int(L[i+1].split()[1]); dt = float(L[i+2].split()[2]); X = np.array([[float(v) for v in q.split()] for q in L[i+3:i+3+n]]); of = np.array(of); c = 0; Rw, Pw = [None]*len(nm), [None]*len(nm)
    for j in range(len(nm)):
        d = X[:, c:c+len(ch[j])]; c += len(ch[j]); po = np.tile(of[j], (n, 1)); R = Ro.identity(n)
        if ch[j]:
            k = [q for q in range(len(ch[j])) if 'rotation' in ch[j][q]]; R = Ro.from_euler(''.join(ch[j][q][0] for q in k), d[:, k], degrees=True)
            for q, a in enumerate(ch[j]):
                if 'position' in a: po[:, 'XYZ'.index(a[0])] = d[:, q]+(0 if pa[j] < 0 else of[j]['XYZ'.index(a[0])])
        if pa[j] < 0: Rw[j], Pw[j] = R, po
        else: Rw[j] = Rw[pa[j]]*R; Pw[j] = Pw[pa[j]]+Rw[pa[j]].apply(po)
    return dict(ten=nm, cha=pa, off=of, R=Rw, P=np.stack(Pw, 1), dt=dt, n=n)
def xuong(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20+n]); jt = J['skins'][0]['joints']; N = J['nodes']; par = {c: i for i, x in enumerate(N) for c in x.get('children', [])}; H = {}
    def g(i): return np.array(N[i].get('translation', [0, 0, 0]), float)+(g(par[i]) if i in par else 0)
    for i in jt: H[N[i]['name']] = g(i)
    return H, {N[i]['name']: (N[par[i]]['name'] if i in par else None) for i in jt}
