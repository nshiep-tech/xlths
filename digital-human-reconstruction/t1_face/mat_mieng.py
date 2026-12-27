"""Sua hinh khoi mi mat va moi cho khop duong mi, duong moi trong anh truoc. Goi tu grid.py, truoc khi phu mau.
   Mi: lam phang cho mi bi gap (dung lai tu luoi goc), roi dat vong mi trung moc anh, om sat cau mat. Moi: khep khe ho."""
import os, numpy as np, scipy.sparse as sp
from scipy.interpolate import RBFInterpolator
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree
from fit import B, RL, EYEI, C0, DIST
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
CAU = np.array([.0149, .0149, .0128])                                       # ban truc cau mat (m)
XOAY = np.radians(0)                                                        # xoay mat cau ra ngoai: duoi mat lui sau nhu trong anh nghieng (khoang 12 mm)
def cau(X, e): c = (X[e].max(0)+X[e].min(0))/2; f = c[1]-np.ptp(X[e][:, 0])/2*1.02; return np.array([c[0]+np.sign(c[0])*.0004, f+np.hypot(CAU[0]*np.sin(XOAY), CAU[1]*np.cos(XOAY)), c[2]+.0022])   # giu nguyen diem truoc nhat
def xoay(sg): c, s = np.cos(XOAY), np.sin(XOAY)*sg; return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])   # cot dia phuong -> the gioi (hang), sg = +1 mat trai
def mat_truoc(dx, dz, sg):
    """y (so voi tam) cua mat truoc cau tai do lech ngang dx, doc dz"""
    c, s = np.cos(XOAY), np.sin(XOAY)*sg; a2, b2 = CAU[0]**2, CAU[1]**2; A = s*s/a2+c*c/b2; B_ = dx*c*(-s)/a2+dx*s*c/b2; C_ = (dx*c)**2/a2+(dx*s)**2/b2+dz**2/CAU[2]**2-1
    return (-B_-np.sqrt(np.maximum(B_**2-A*C_, 0)))/A
def vong(F, n):
    """cac vong dinh quanh lo mat trai, mat phai, mieng: khoang cach (so canh) toi mep lo"""
    E = np.sort(np.vstack([F[:, [i, (i+1) % 4]] for i in range(4)]), 1); E = E[E[:, 0] != E[:, 1]]; u, c = np.unique(E, axis=0, return_counts=True); g = lambda e: sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr()
    b = u[c == 1]; _, l = connected_components(g(b), False); A = g(u); o = []
    for i in np.unique(l[b]):
        v = np.where(l == i)[0]
        if len(v) < 150: o.append((B[v, 0].mean(), dijkstra(A, False, v, unweighted=True, min_only=True)))
    m = {}; [m.__setitem__('mieng' if abs(x) < .01 else 'trai' if x > 0 else 'phai', d) for x, d in o]; return m
LUI, RONG = .0030, .0170                                                    # vung duoi mat: lui sau toi da, ban kinh (m), do tu anh nghieng
def lui_duoi_mat(X, e):
    """hoc mat phia ngoai va dau thai duong lui sau: luoi goc phang hon anh nghieng"""
    c = (X[e].max(0)+X[e].min(0))/2; g = np.array([c[0]+np.sign(c[0])*.0175, c[2]]); r = np.hypot(X[:, 0]-g[0], (X[:, 2]-g[1])*.85); O = X.copy(); O[:, 1] += LUI*np.exp(-(r/RONG)**2)*(X[:, 1] < -.02); O[e] = X[e]; return O
def len_anh(proj, p, P, y):
    """diem 3D co do sau y, chieu dung vao diem anh P"""
    X = np.c_[np.zeros(len(P)), y, np.zeros(len(P))]
    for _ in range(8): q = proj(X, p)[0]; X[:, 0] += (P[:, 0]-q[:, 0])/p[5]; X[:, 2] -= (P[:, 1]-q[:, 1])/p[5]
    return X
def mat(X, d, e, g, proj, p):
    O = X.copy(); near = np.where(d <= 11)[0]; far = np.where((d >= 12) & (d <= 17))[0]; Y = X.copy(); Y[near] = B[near]+RBFInterpolator(B[far], (X-B)[far], kernel='thin_plate_spline', smoothing=1e-7)(B[near]); r = np.where(d == 2)[0]
    t = RL[g]; i, j = t[:, 0].argmin(), t[:, 0].argmax(); k = lambda a, b: t[np.arange(a, a+((b-a) % 16)+1) % 16]; c1, c2 = k(i, j), k(j, i)[::-1]; up, lo = (c1, c2) if c1[:, 1].mean() < c2[:, 1].mean() else (c2, c1)
    b = B[r]; l, h = b[:, 0].argmin(), b[:, 0].argmax(); s = (b[:, 0]-b[l, 0])/(b[h, 0]-b[l, 0]); tren = b[:, 2] > b[l, 2]+(b[h, 2]-b[l, 2])*s
    x = t[i, 0]+s*(t[j, 0]-t[i, 0]); P = np.c_[x, np.where(tren, np.interp(x, up[:, 0], up[:, 1]), np.interp(x, lo[:, 0], lo[:, 1]))]
    c = cau(X, e); y = Y[r, 1]
    for _ in range(4): Q = len_anh(proj, p, P, y); y = np.minimum(c[1]+mat_truoc(Q[:, 0]-c[0], Q[:, 2]-c[2], np.sign(c[0]))-.0009, Y[r, 1]+.014)
    D = Q-Y[r]; dd, ii = cKDTree(Y[r]).query(Y[near], 6); w = 1/(dd+3e-4)**2; w /= w.sum(1)[:, None]; dv = (D[ii]*w[..., None]).sum(1); Z = Y[near]+dv*np.exp(-(np.maximum(dd[:, 0]-.001, 0)/(.0055+.0045*ss(.002, .014, (Y[near][:, 0]-c[0])*np.sign(c[0]))))**2)[:, None]; dn = d[near]
    ins = dn < 2; Z[ins] = Y[near][ins]+dv[ins]; Z[ins, 1] += .0012*(2-dn[ins])                             # mep trong: giau sau mat cau
    a = ss(11.5, 7, dn)[:, None]; O[near] = X[near]*(1-a)+Z*a; print('mi mat: doi mm tb/max', (np.linalg.norm(D, axis=1).mean()*1e3).round(2), (np.linalg.norm(D, axis=1).max()*1e3).round(2)); return O
TREN, DUOI = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308], [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308]
def moi(X, d, proj, p):
    """hai moi gap nhau dung tai duong khep moi trong anh truoc"""
    J = __import__('lay_bieu_cam').doc(os.environ['T1_WORK']+'/bieu_cam.npz')['jawOpen']; ha = np.linalg.norm(J, axis=1); k = np.where(d <= 9)[0]; duoi = np.zeros(len(X), bool); duoi[k] = ha[k] > ha[k].max()*.5; O = X.copy(); g = np.linspace(-.0225, .0225, 46); zu, zl, yy = [], [], []
    for x in g: q = k[np.abs(X[k, 0]-x) < .0014]; u, l = q[~duoi[q]], q[duoi[q]]; zu.append(X[u, 2].min() if len(u) else np.nan); zl.append(X[l, 2].max() if len(l) else np.nan)
    zu, zl = np.array(zu), np.array(zl); ho = zu-zl; ok = ~np.isnan(ho); print('khe moi mm (- la da chong)', (ho[ok][::5]*1e3).round(2)); ho = np.interp(g, g[ok], np.maximum(ho[ok], -.0002)); zm = np.interp(g, g[ok], ((zu+zl)/2)[ok]); s = np.interp(np.abs(g), [0, .019, .0225], [1, 1, .4]); P = (RL[TREN]+RL[DUOI])/2; K = len_anh(proj, p, P, np.interp(P[:, 0], P[[0, 5, 10], 0], [-.094, X[k, 1].min()+.004, -.094])); j = np.argsort(K[:, 0]); zt = np.interp(g, K[j, 0], K[j, 2]); print('duong khep moi: anh - luoi mm', ((zt-zm)[::5]*1e3).round(2)); nang = (zt-zm)*np.interp(np.abs(g), [0, .021, .0225], [1, 1, .6])
    v = np.where((np.abs(X[:, 0]) < .026) & (np.abs(X[:, 2]-np.interp(X[:, 0], g, zm)) < .02) & (d < 30))[0]; duoi[v] = ha[v] > .5*ha[k].max(); w = np.exp(-((X[v, 2]-np.interp(X[v, 0], g, zm))/.0055)**2)*ss(.026, .0205, np.abs(X[v, 0])); m = (np.interp(X[v, 0], g, ho*s)+.0009)/2; O[v, 2] += np.where(duoi[v], m, -m)*w; r2 = (X[v, 2]-np.interp(X[v, 0], g, zm))/.0085; O[v, 2] += np.interp(X[v, 0], g, nang)*np.exp(-r2**2)*ss(.028, .0215, np.abs(X[v, 0])); return O
def sua(X, F, eL, eR, proj, p):
    r = vong(F, len(X)); X = lui_duoi_mat(lui_duoi_mat(X, eL), eR); X = mat(X, r['trai'], eL, EYEI[16:], proj, p); X = mat(X, r['phai'], eR, EYEI[:16], proj, p); return moi(X, r['mieng'], proj, p)
def toi(X, F, q):
    """do kin (0 kin, 1 thoang) cua cac dinh q: ban tia nua cau vao luoi mat F"""
    T = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); c = X[q].mean(0); T = T[np.linalg.norm(X[T].mean(1)-c, axis=1) < .035]; from numba import njit, prange
    N = np.zeros_like(X); f = np.cross(X[T[:, 1]]-X[T[:, 0]], X[T[:, 2]]-X[T[:, 0]]); [np.add.at(N, T[:, i], f) for i in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None]+1e-15
    k = np.arange(96)+.5; th = np.arccos(1-2*k/96); ph = np.pi*(1+5**.5)*k; R = np.c_[np.cos(ph)*np.sin(th), np.sin(ph)*np.sin(th), np.cos(th)]
    @njit(parallel=True, cache=False)
    def chay(P, N, A, E1, E2, R):
        o = np.zeros(len(P))
        for i in prange(len(P)):
            n = h = 0.
            for r in R:
                co = r[0]*N[i, 0]+r[1]*N[i, 1]+r[2]*N[i, 2]
                if co < .1: continue
                n += co; bi = False
                for t in range(len(A)):
                    px = r[1]*E2[t, 2]-r[2]*E2[t, 1]; py = r[2]*E2[t, 0]-r[0]*E2[t, 2]; pz = r[0]*E2[t, 1]-r[1]*E2[t, 0]; de = E1[t, 0]*px+E1[t, 1]*py+E1[t, 2]*pz
                    if abs(de) < 1e-14: continue
                    sx, sy, sz = P[i, 0]-A[t, 0], P[i, 1]-A[t, 1], P[i, 2]-A[t, 2]; u = (sx*px+sy*py+sz*pz)/de
                    if u < 0 or u > 1: continue
                    qx = sy*E1[t, 2]-sz*E1[t, 1]; qy = sz*E1[t, 0]-sx*E1[t, 2]; qz = sx*E1[t, 1]-sy*E1[t, 0]; v = (r[0]*qx+r[1]*qy+r[2]*qz)/de
                    if v < 0 or u+v > 1: continue
                    if (E2[t, 0]*qx+E2[t, 1]*qy+E2[t, 2]*qz)/de > 1e-5: bi = True; break
                if not bi: h += co
            o[i] = h/max(n, 1e-9)
        return o
    return chay(X[q]+N[q]*2e-4, N[q], X[T[:, 0]], X[T[:, 1]]-X[T[:, 0]], X[T[:, 2]]-X[T[:, 0]], R)

def min_luoi(a, F, n):
    """lam min gia tri dinh tren luoi"""
    E = np.vstack([F[:, [i, (i+1) % 4]] for i in range(4)]); E = E[E[:, 0] != E[:, 1]]; N = len(a); A = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (N, N)).tocsr(); A = A+A.T; g = np.asarray(A.sum(1)).ravel(); a = np.asarray(a, float).copy()
    for _ in range(n): a = np.where(g > 0, .4*a+.6*(A@a)/np.maximum(g, 1), a)
    return a
