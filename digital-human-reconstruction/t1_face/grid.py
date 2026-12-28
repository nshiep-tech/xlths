"""Luoi day dac cho ca dau + toc: hinh khoi tu bong cua anh, mau lay truc tiep tu anh theo goc nhin (khong anh sang gia)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit; from fit import *
from skin import FV, q, X, PO, hairmask
from numba import njit
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import gaussian_filter1d, gaussian_filter
@njit(cache=True)
def zbuf(P, D_, T, A, S):
    zb = np.full((S, S), 1e9); out = np.zeros((S, S, A.shape[1]))
    for k in range(len(T)):
        i, j, l = T[k]; ax, ay = P[i]; bx, by = P[j]; cx, cy = P[l]; d = (bx-ax)*(cy-ay)-(cx-ax)*(by-ay)
        if abs(d) < 1e-9: continue
        for y in range(max(0, int(min(ay, by, cy))), min(S-1, int(max(ay, by, cy))+1)+1):
            for x in range(max(0, int(min(ax, bx, cx))), min(S-1, int(max(ax, bx, cx))+1)+1):
                w2 = ((x-ax)*(cy-ay)-(cx-ax)*(y-ay))/d; w3 = ((bx-ax)*(y-ay)-(x-ax)*(by-ay))/d; w1 = 1-w2-w3
                if w1 < -1e-6 or w2 < -1e-6 or w3 < -1e-6: continue
                z = w1*D_[i]+w2*D_[j]+w3*D_[l]
                if z < zb[y, x]:
                    zb[y, x] = z
                    for c in range(A.shape[1]): out[y, x, c] = w1*A[i, c]+w2*A[j, c]+w3*A[l, c]
    return zb, out
un = lambda v: v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-12)
def fg(v):
    im = ref[v].astype(np.float32); y, x = np.mgrid[0:1254, 0:1254]/1254.; k = np.r_[[[a, b] for a in range(5, 1250, 40) for b in (6, 1247)]]; k = k[k[:, 0] < 850]; A = np.c_[np.ones(len(k)), k/1254.]; bg = sum(c[None, None]*m[..., None] for c, m in zip(np.linalg.lstsq(A, im[k[:, 0], k[:, 1]], rcond=None)[0], (np.ones_like(x), y, x)))
    m = (np.linalg.norm(im-bg, axis=2) > 26).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9))); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9))); inv = (1-m).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(inv)
    for i in range(1, n):
        if st[i, 4] < 4000: m[lb == i] = 1
    return m
C1 = np.array([0, .0, .045])
def fixneck(X):
    """day gay ra dung mep gay trong anh nghieng"""
    m = fg('left'); P = proj(X, PO['left'])[0]; k = PO['left'][5]; bk = (X[:, 1] > 0) & (np.abs(X[:, 0]) < .03); rows = np.arange(700, 1061, 20); g = []
    for y in rows:
        q_ = bk & (np.abs(P[:, 1]-y) < 14); e = np.where(m[y, 500:940])[0]; g.append((e[-1]+500-P[q_, 0].max())/k if q_.any() and len(e) else np.nan)
    g = np.array(g); ok = ~np.isnan(g); g = gaussian_filter1d(np.interp(rows, rows[ok], g[ok]), 1.5).clip(0, .035); d = np.interp(P[:, 1], np.r_[480, rows], np.r_[0, g]); t = np.clip((X[:, 1]+.02)/.06, 0, 1); O = X.copy(); O[:, 1] += d*t*t*(3-2*t); print('gay lui mm', (g*1000).round(1)[::3]); return O
def fixear(X):
    """nan vanh tai ve dung vi tri, kich thuoc trong anh nghieng (moc tuong ung luoi -> anh, o cat 520,400 phong 2 lan)"""
    a = np.array([(240, 198), (340, 255), (382, 340), (355, 430), (270, 500), (160, 552), (85, 515), (140, 432), (165, 370), (185, 215), (282, 380), (225, 235)], float); b = np.array([(345, 126), (420, 180), (442, 260), (410, 360), (320, 455), (240, 499), (193, 462), (215, 385), (238, 318), (275, 155), (358, 300), (330, 168)], float)
    t = np.linspace(0, 2*np.pi, 16, endpoint=False); ring = np.c_[260+270*np.cos(t), 350+300*np.sin(t)]; rb = RBFInterpolator(np.vstack([a, ring]), np.vstack([b-a, ring*0]), kernel='thin_plate_spline', smoothing=2); sg = np.where(X[:, 0] < 0, -1., 1.); P = proj(X*np.c_[sg, sg*0+1, sg*0+1], PO['left'])[0]; p = (P-[520, 400])*2; r = np.hypot((p[:, 0]-260)/270, (p[:, 1]-350)/300); s = (r < 1) & (np.abs(X[:, 0]) > .045); d = np.zeros_like(p); d[s] = rb(p[s])/2/PO['left'][5]; O = X.copy(); O[:, 1] += d[:, 0]; O[:, 2] -= d[:, 1]; return O
X = fixear(fixneck(X)); import mat_mieng; from skin import FM; import khoi_mat; X = mat_mieng.sua(khoi_mat.mui(khoi_mat.cong_ma(X, FV[~FM])), FV[~FM], eL, eR, proj, PO['front']); X0_ = X
CHINH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../chinh_anh/ket_qua')  # ket qua chinh bang PyTorch (chinh_anh/chinh.py)
CHINH = os.environ.get('CHINH', CHINH); CHINH = None if os.environ.get('KHONG_CHINH') or not os.path.exists(CHINH+'/chinh.npz') else CHINH
if CHINH: _c = np.load(CHINH+'/chinh.npz'); _t = np.clip((X[:, 2]-(-0.0991+.006))/.034, 0, 1); X = X+khoi_mat.can_doi(_c['dX'])*(_t*_t*(3-2*_t))[:, None];      # quanh cho noi co voi than (-0.0991) giu nguyen de hai lop da khong chong nhau
X = khoi_mat.ranh_canh(X)
if CHINH: [PO.__setitem__(v, _c['po_'+v].astype(float)) for v in PO]
zpx = lambda y: C1[2]-(y-proj(C1[None], PO['left'])[0][0, 1])/PO['left'][5]
def polar(v, cut=None):
    """ban kinh bong theo goc nang (met), trong mat phang anh"""
    m = fg(v).copy(); 
    if cut: m[:cut[1], cut[0]:] = 0
    p0 = proj(C1[None], PO[v])[0][0]; k = PO[v][5]; el = np.linspace(-np.pi, np.pi, 361); r = np.arange(60, 700, 1.); R = np.zeros(361)
    for i, a in enumerate(el):
        x, y = p0[0]+r*np.cos(a), p0[1]-r*np.sin(a); ok = (x >= 0) & (x < 1254) & (y >= 0) & (y < 1254); s = np.zeros(len(r), bool); s[ok] = m[y[ok].astype(int), x[ok].astype(int)] > 0; j = np.where(s)[0]; R[i] = r[j[-1]] if len(j) else 60
    return el, gaussian_filter1d(R, 3, mode='wrap')/k
def earset():
    """dinh vanh tai nho ra khoi hop so (hai ben)"""
    P = proj(X*np.where(X[:, :1] < 0, [[-1, 1, 1]], [[1, 1, 1]]), PO['left'])[0]; dx, dy = P[:, 0]-678, P[:, 1]-552; c, s = np.cos(np.radians(15)), np.sin(np.radians(15)); e = ((dx*c+dy*s)/66)**2+((-dx*s+dy*c)/104)**2
    return (e < 1) & (np.abs(X[:, 0]) > .055), e
def shell(nu=200, nv=140):
    ef, Rf = polar('front'); es, Rl = polar('left', (948, 600)); f = lambda a: np.interp(a, ef, Rf); g_ = lambda a: np.interp(a, es, Rl)
    th = np.linspace(-np.pi, np.pi, nu, endpoint=False); el = np.linspace(-1.05, np.pi/2-.002, nv); T_, E_ = np.meshgrid(th, el); ct, st = np.cos(T_), np.sin(T_)
    side = (f(E_)+f(np.pi-E_))/2*1.035; fr = g_(np.pi-np.clip(E_, np.arctan2(zpx(350)-C1[2], .1), 9)); bk = g_(E_); dep = np.where(st < 0, fr, bk)        # y<0: phia mat
    r = 1/np.sqrt(ct**2/side**2+st**2/dep**2)
    # ep luoi toc sat da o phia mat de khong lech goc nhin
    from scipy.spatial import cKDTree
    er, _ = earset(); Y = X[(X[:, 2] > -.06) & ~er]-C1; ry = np.linalg.norm(Y, axis=1); D3 = np.stack([np.cos(E_)*ct, np.cos(E_)*st, np.sin(E_)], -1); dd, ii = cKDTree(Y/ry[:, None]).query(D3.reshape(-1, 3), 12); wn = 1/(dd+.02)**3; rs = np.where(dd < .12, ry[ii], 0).max(1); rs = np.where((rs < .03) & (dd[:, 0] < .6), (ry[ii]*wn).sum(1)/wn.sum(1), rs).reshape(r.shape); rs = gaussian_filter(rs, 2, mode=('nearest', 'wrap'))
    ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); z = C1[2]+r*np.sin(E_)
    k = ss(.05, .5, -st)*ss(zpx(290), zpx(385), z)                       # duoi long may moi ap sat da; phia tren giu do phong cua toc mai
    k = np.maximum(k, ss(-.1, .3, st)*(ct**2*ss(zpx(480), zpx(640), z)+st**2*ss(zpx(715), zpx(775), z))); 
    V0 = C1+np.stack([r*np.cos(E_)*ct, r*np.cos(E_)*st, r*np.sin(E_)], -1); P0 = proj((V0*np.where(V0[..., :1] < 0, -1, 1)*[1, 0, 0]+V0*[0, 1, 1]).reshape(-1, 3), PO['left'])[0].reshape(*r.shape, 2); ee = np.hypot((P0[..., 0]-690)/95, (P0[..., 1]-560)/135)
    k = np.maximum(k, ss(1.2, .85, ee)*ss(.35, .7, np.abs(ct)))       # quanh tai: toc om sat da dau, tai nho qua lop toc
    r = np.where(rs > .03, r*(1-k)+np.minimum(r, rs+.003-.0042*ss(1.02, .78, ee))*k, r); r = gaussian_filter(r, 1.6, mode=('nearest', 'wrap')); V = C1+np.stack([r*np.cos(E_)*ct, r*np.cos(E_)*st, r*np.sin(E_)], -1); i = np.arange(nu*nv).reshape(nv, nu); a, b, c, d = i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]
    return V.reshape(-1, 3), np.vstack([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
def bun():
    u, v = np.meshgrid(np.linspace(0, 2*np.pi, 48, endpoint=False), np.linspace(-np.pi/2, np.pi/2, 28)); from look_geo import unproj; c = unproj(PO['left'], 1048., 360., 0.); c[0] = 0; k = PO['left'][5]; dy, dz = np.cos(v)*np.sin(u), np.sin(v); an = np.arctan2(dz*222, dy*112); m = fg('left').copy(); m[:, :940] = 0; ra = np.linspace(-np.pi, np.pi, 181); R_ = []
    for a_ in ra:
        t = np.arange(20, 260.); x_, y_ = 1048+t*np.cos(a_), 360-t*np.sin(a_); ok = (x_ < 1254) & (y_ > 0); hit_ = np.where(m[y_[ok].astype(int), x_[ok].astype(int)])[0]; e0 = 1/np.hypot(np.cos(a_)/112, np.sin(a_)/222); R_.append((t[hit_[-1]] if len(hit_) else e0)/e0 if np.cos(a_) > -.55 else 1)
    f_ = np.interp(an, ra, gaussian_filter1d(R_, 9, mode='wrap')).clip(.6, 1.25); lob = 1-.0*u; V = c+np.stack([np.cos(v)*np.cos(u)*.060*(.55+.45*f_), dy*112/k*f_, dz*222/k*f_], -1); i = np.arange(48*28).reshape(28, 48); a, b, c_, d = i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]
    return V.reshape(-1, 3), np.vstack([np.stack([a, b, c_], -1).reshape(-1, 3), np.stack([a, c_, d], -1).reshape(-1, 3)])
def vnorm(V, T):
    fn = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); o = np.zeros_like(V); [np.add.at(o, T[:, i], fn) for i in range(3)]; return un(o)
def build():
    TF = np.vstack([FV[:, [0, 1, 2]], FV[:, [0, 2, 3]]]); parts = [(X, TF, 0)]
    for e in (eL, eR):                                  # cau mat
        Vb, Tb = sphere(); parts.append((mat_mieng.cau(X, e)+(Vb*mat_mieng.CAU)@mat_mieng.xoay(np.sign(X[e][:, 0].mean())), Tb, 0))
    Vs, Ts = shell(); parts.append((Vs, Ts, 1)); Vb, Tb = bun(); parts.append((Vb, Tb, 1)); o = 0; Vv, Tt, L_, Nn = [], [], [], []
    for V, T, l in parts:
        n = vnorm(V, T); n = n if (n*(V-V.mean(0))).sum(1).mean() > 0 else -n; Vv.append(V); Tt.append(T+o); L_.append(np.full(len(V), l)); Nn.append(n); o += len(V)
    return np.vstack(Vv), np.vstack(Tt), np.concatenate(L_), np.vstack(Nn)
def sphere():
    u, v = np.meshgrid(np.linspace(0, 2*np.pi, 40, endpoint=False), np.linspace(-np.pi/2, np.pi/2, 24)); i = np.arange(40*24).reshape(24, 40); a, b, c_, d = i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]
    return np.stack([np.cos(v)*np.cos(u), np.cos(v)*np.sin(u), np.sin(v)], -1).reshape(-1, 3), np.vstack([np.stack([a, b, c_], -1).reshape(-1, 3), np.stack([a, c_, d], -1).reshape(-1, 3)])
