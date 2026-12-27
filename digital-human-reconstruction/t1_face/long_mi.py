"""Long mi tren bang soi that (khoi 3D) thay cho long mi in bet tren mi mat. Goi tu bake.py. Vi tri goc lay theo vong mi, di theo bieu cam nham mat."""
import numpy as np, cv2
from mat_mieng import vong
SOI, DOT = 74, 6
s_ = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def vong_tren(X, F):
    """dinh mep mi tren moi mat, xep tu trong ra ngoai"""
    d = vong(F, len(X)); o = []
    for k, sg in (('trai', 1), ('phai', -1)):
        r = np.where(d[k] == 2)[0]; b = X[r]; l, h = b[:, 0].argmin(), b[:, 0].argmax(); s = (b[:, 0]-b[l, 0])/(b[h, 0]-b[l, 0]); t = b[:, 2] >= b[l, 2]+(b[h, 2]-b[l, 2])*s-1e-6; r = r[t]; o.append((r[np.argsort(X[r, 0]*sg)], sg))
    return o
def tao(X, F, MO, uv):
    """-> dinh, phap tuyen, tam giac, uv, bieu cam cua soi mi. uv: o mau toi trong bang mau da"""
    rn = np.random.default_rng(4); V, T, DM = [], [], {k: [] for k in MO}; n0 = 0
    for r, sg in vong_tren(X, F):
        c = X[r]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; s /= s[-1]; tb = lambda A, u: np.array([np.interp(u, s, A[:, j]) for j in range(3)])
        for i in range(SOI):
            u = np.clip(.13+.86*(i+rn.uniform(-.35, .35))/SOI, .04, 1); L = (.0034+.0034*np.sin(np.pi*min(u*.62, 1)))*rn.uniform(.55, 1.12); L *= s_(0, .22, u)*.55+.45; f = (u-.40)*1.05+rn.normal()*.13; t = np.linspace(0, 1, DOT); g = tb(c, u)+[0, -.0004, .0001]
            p = g+L*np.c_[sg*f*t, -(.80*t-.18*t**2), -.05*t+.62*t**2]; tn = np.gradient(p, axis=0); w = np.cross(tn, [0, -.5, .86]); w /= np.linalg.norm(w, axis=1)[:, None]; b = .000105*(1-t**1.6*.88)*rn.uniform(.8, 1.15); V += [p-w*b[:, None], p+w*b[:, None]]; a = np.arange(DOT-1)+n0; e = a+DOT; T += [np.c_[a, e, e+1], np.c_[a, e+1, a+1]]; n0 += 2*DOT
            for k in MO: q = np.repeat(tb(MO[k][r], u)[None], DOT, 0); q = q+(np.c_[t*0, t*0, -.95*L*t**1.5] if k == 'eyeBlink_'+('L' if sg > 0 else 'R') else 0); DM[k] += [q, q]
    V, T = np.vstack(V), np.vstack(T); return V, np.tile([0, -.8, .6], (len(V), 1)), T, np.tile(np.asarray(uv, float), (len(T), 3, 1)), {k: np.vstack(q) for k, q in DM.items()}
def vach(g, n): k = np.zeros((n, n), np.uint8); r = np.radians(g); c = n//2; d = np.array([np.cos(r), np.sin(r)])*c; cv2.line(k, tuple(int(round(v)) for v in c-d), tuple(int(round(v)) for v in c+d), 1, 1); return k
def xoa_in(o, pos, m, X, F, proj, p):
    """xoa soi mi in tren da mi tren: dong theo chieu ngang nen nep mi (duong ngang) con nguyen"""
    Q = proj(pos.reshape(-1, 3), p)[0].reshape(*m.shape, 2); w = np.zeros(m.shape, np.float32); ke = w.copy(); s = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
    for r, sg in vong_tren(X, F): P = proj(X[r], p)[0]; j = np.argsort(P[:, 0]); y = np.interp(Q[..., 0], P[j, 0], P[j, 1]); x0, x1 = P[j[0], 0], P[j[-1], 0]; h = y-Q[..., 1]; ke = np.maximum(ke, s(6.5, .5, np.abs(h+1))*s(x0-9, x0+12, Q[..., 0])*s(x1+9, x1-12, Q[..., 0])*(pos[..., 1] < -.03)*m); w = np.maximum(w, s(-1, 2, h)*s(34, 24, h)*s(x0-44, x0-24, Q[..., 0])*s(x1+44, x1+24, Q[..., 0])*(pos[..., 1] < -.03)*m)
    o = o.astype(np.float32); c = cv2.GaussianBlur(np.min([cv2.morphologyEx(o, cv2.MORPH_CLOSE, vach(g, 23)) for g in (-32, -20, -10, 0, 10, 20, 32)], 0), (0, 0), 2.2, sigmaY=.8); w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 2)[..., None]; o = o*(1-w)+c*w; ke = cv2.GaussianBlur(ke.astype(np.float32), (0, 0), 1.5)[..., None]*.8; return o*(1-ke)+np.minimum(o, [44, 42, 58])*ke      # ke mi: vien toi mem sat chan mi
def o_trong(m, n=40):
    """tim o vuong n x n khong thuoc manh UV nao -> goc tren trai"""
    d = cv2.distanceTransform(np.pad(1-m.astype(np.uint8), 1), 2, 5)[1:-1, 1:-1]; y, x = np.unravel_index(d.argmax(), d.shape); print('o trong uv', d.max()); return y, x
