"""Mi mat truot tren mat cau: hinh bieu cam di theo duong thang nen giua duong mi chui vao nhan cau. Day ra ngoai o cuoi hinh,
va them hinh phu eyeBlinkHalf_L/R (trong so 4w(1-w), w = do nham) cho giua duong."""
import numpy as np, mat_mieng
MI = ('eyeBlink', 'eyeSquint', 'eyeWide', 'eyeLookDown', 'eyeLookUp', 'cheekSquint')
def sua(MO, X, F, eL, eR):
    n = len(X); d = mat_mieng.vong(F, n); vung = {}
    for k, e, s in (('trai', eL, '_L'), ('phai', eR, '_R')):
        c = mat_mieng.cau(X, e); r = d[k]; v = np.where((r <= 12) & (X[:, 1] < c[1]+.002))[0]; w = np.interp(r[v], [0, 7, 12], [1, 1, 0]); s0 = np.linalg.norm((X[v]-c)/mat_mieng.CAU, axis=1); vung[s] = (v, c, w, np.clip(s0, 1.034, 1.07))
    def day(P, s, them=0):
        v, c, w, t = vung[s]; q = P[v]-c; m = np.linalg.norm(q/mat_mieng.CAU, axis=1); return v, q*(np.maximum((t+them)/m, 1)-1)[:, None]*w[:, None]
    for s, k in (('_L', 'trai'), ('_R', 'phai')):           # cuoi: khong keo da sat mi, viec nang mi duoi de cheekSquint lo
        MO['mouthSmile'+s][:n] *= np.interp(d[k], [4, 14], [0, 1])[:, None]
        MO['cheekSquint'+s][:n] *= np.interp(d[k], [2, 11], [0, 1])[:, None]
    for s in ('_L', '_R'):
        for k in MI:
            v, a = day(X+MO[k+s][:n], s, .012*(k in ('cheekSquint', 'eyeSquint'))); print(k+s, 'day mi ra toi da mm', round(float(np.linalg.norm(a, axis=1).max()*1e3), 2)); MO[k+s][v] += a
        h = np.zeros_like(MO['eyeBlink_L']); v, a = day(X+.5*MO["eyeBlink"+s][:n], s, .014); h[v] = a; MO['eyeBlinkHalf'+s] = h; print('giua duong', s, round(float(np.linalg.norm(a, axis=1).max()*1e3), 2))
    return MO
