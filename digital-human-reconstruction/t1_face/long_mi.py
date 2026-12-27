"""Long mi tren bang soi that (khoi 3D) thay cho long mi in bet tren mi mat. Goi tu bake.py. Vi tri goc lay theo vong mi, di theo bieu cam nham mat."""
import numpy as np, cv2
from mat_mieng import vong
SOI, DOT = 62, 7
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
            u = np.clip(.13+.86*(i+rn.uniform(-.35, .35))/SOI, .04, 1); L = (.0032+.0036*np.sin(np.pi*min(u*.66, 1)))*rn.choice([rn.uniform(.5, .75), rn.uniform(.85, 1.2)]); L *= s_(0, .22, u)*.55+.45; f = (u-.40)*1.05+rn.normal()*.17; t = np.linspace(0, 1, DOT); g = tb(c, u)+[0, -.0004, .0001]
            p = g+L*np.c_[sg*f*t, -(.80*t-.18*t**2), -.05*t+.62*t**2]; tn = np.gradient(p, axis=0); w = np.cross(tn, [0, -.5, .86]); w /= np.linalg.norm(w, axis=1)[:, None]; b = .00017*(1-t**1.6*.88)*rn.uniform(.8, 1.15); V += [p-w*b[:, None], p+w*b[:, None]]; a = np.arange(DOT-1)+n0; e = a+DOT; T += [np.c_[a, e, e+1], np.c_[a, e+1, a+1]]; n0 += 2*DOT
            for k in MO: q = np.repeat(tb(MO[k][r], u)[None], DOT, 0); q = q+(np.c_[t*0, t*0, -.95*L*t**1.5] *dict(eyeBlink=1, eyeLookDown=.45, eyeWide=-.12, eyeSquint=.12).get(k[:-2], 0)*(k[-1] == ('L' if sg > 0 else 'R'))); DM[k] += [q, q]
    V, T = np.vstack(V), np.vstack(T); return V, np.tile([0, -.8, .6], (len(V), 1)), T, np.tile(np.asarray(uv, float), (len(T), 3, 1)), {k: np.vstack(q) for k, q in DM.items()}
def vach(g, n): k = np.zeros((n, n), np.uint8); r = np.radians(g); c = n//2; d = np.array([np.cos(r), np.sin(r)])*c; cv2.line(k, tuple(int(round(v)) for v in c-d), tuple(int(round(v)) for v in c+d), 1, 1); return k
NEP = {-1: [(565.7, 497), (561.6, 487.4), (552, 475), (538.6, 464.3), (522.3, 458.3), (506, 455.3), (489.7, 457.5), (473.4, 463), (460, 471), (451.7, 479)], 1: [(679, 488.7), (689.3, 471), (703, 459.4), (716.4, 453.4), (732.7, 450.7), (749, 451.5), (765.3, 456.7), (779, 465.6), (789.7, 475)]}   # nep mi doc tu anh truoc (diem anh)
def xoa_in(o, pos, m, X, F, proj, p):
    """bau mi tren: bo long mi in bet, trai lai da sach tu tren nep mi xuong, ve lai nep mi theo dung duong trong anh, ke mi manh sat chan mi"""
    from scipy.interpolate import PchipInterpolator
    Q = proj(pos.reshape(-1, 3), p)[0].reshape(*m.shape, 2).astype(np.float32); x, y = Q[..., 0], Q[..., 1]; o = o.astype(np.float32); tr = (pos[..., 1] < -.03)*m; an = cv2.imread(__file__.replace('long_mi.py', 'ref/front.png')).astype(np.float32); an = cv2.GaussianBlur(cv2.morphologyEx(an, cv2.MORPH_CLOSE, np.ones((11, 11))), (0, 0), 3)
    for r, sg in vong_tren(X, F):
        P = proj(X[r], p)[0]; j = np.argsort(P[:, 0]); xl, yl = P[j].T; N = np.array(sorted(NEP[sg])); f = PchipInterpolator(N[:, 0], N[:, 1], extrapolate=False); x0, x1 = N[0, 0], N[-1, 0]; yn = np.nan_to_num(f(np.clip(x, x0, x1)), nan=N[0, 1]); ng = np.maximum((x-xl[-1])*sg if sg > 0 else xl[0]-x, 0); ym = np.interp(x, xl, yl)+np.minimum(ng, 24)*.36; h, n = ym-y, y-yn            # h: cao tren chan mi, n: duoi nep mi
        ten = s_(x0-14, x0+14, x)*s_(x1+14, x1-14, x); w = cv2.GaussianBlur((s_(-23, -15, n)*s_(-1.5, 1, h)*ten*tr).astype(np.float32), (0, 0), 1.6)[..., None]
        xa = np.minimum(x, x0*.52+x1*.48) if sg > 0 else np.maximum(x, x0*.48+x1*.52); ya = np.nan_to_num(f(np.clip(xa, x0, x1)), nan=N[0, 1]); tren = cv2.remap(an, xa.astype(np.float32), (ya-10).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); cu = cv2.remap(o, *np.meshgrid(np.arange(o.shape[1], dtype=np.float32), np.arange(o.shape[0], dtype=np.float32)), cv2.INTER_LINEAR); van = cu-cv2.GaussianBlur(cu, (0, 0), 1.2); van = np.clip(van, -2, 2)
        nen_ = (np.abs(n+20) < 4)*tr*ten; tr_ = nen_*(np.abs(xa-x) < .5); ty = (cu*tr_[..., None]).sum((0, 1))/np.maximum((tren*tr_[..., None]).sum((0, 1)), 1); c = tren*np.clip(ty, .85, 1.18)*(1-(s_(2, 10, n)*.05)[..., None]*[1.1, 1.1, .5])*(1-(s_(12, 0, h)*.40)[..., None]*[1, 1, .75])+van
        o = o*(1-w)+c*w; vn = np.exp(-(n/1.25)**2)*.52+np.exp(-((n-2.2)/2.6)**2)*.16; mo = s_(x0-2, x0+16, x)*s_(x1+2, x1-16, x)*.75+.25*ten; o *= 1-(vn*mo*tr*(h > 1))[..., None]*[1, .92, .62]
        l, u = xl[0], xl[-1]; ngoai = np.clip((x-l)/(u-l), 0, 1); ngoai = ngoai if sg > 0 else 1-ngoai; day = (.7+3.4*ngoai)*(1-.75*np.clip(ng/20, 0, 1)); ke = np.exp(-(np.maximum(np.abs(h-day*.35)-day*.5, 0)/1.2)**2)*(s_(l-4, l+16, x)*s_(u+22, u+6, x) if sg > 0 else s_(l-22, l-6, x)*s_(u+4, u-16, x))*(.74+.2*ngoai)*tr; ke = ke[..., None]; o = o*(1-ke)+np.minimum(o, [24, 22, 30])*ke
    return o
def o_trong(m, n=40):
    """tim o vuong n x n khong thuoc manh UV nao -> goc tren trai"""
    d = cv2.distanceTransform(np.pad(1-m.astype(np.uint8), 1), 2, 5)[1:-1, 1:-1]; y, x = np.unravel_index(d.argmax(), d.shape); print('o trong uv', d.max()); return y, x
