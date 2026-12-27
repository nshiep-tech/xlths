"""Do cong khuon mat va mui. Goi tu grid.py, truoc mat_mieng.sua.
   cong_ma: ba anh khong cho biet do sau go ma, khi khop luoi bi vuong nhu hop. Lay do cong ngang tu khuon trung binh ICT (quet nguoi that), giu nguyen be rong va duong giua mat.
   mui: thu mieng lo mui ve khe mong nhu anh truoc.  sau_mui: do sau trong long mui (m), de to toi dan."""
import numpy as np, scipy.sparse as sp
from scipy.ndimage import gaussian_filter1d
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
import mat_mieng
from fit import B
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); S = np.array([-1, 1, 1]); NG = 11248
_m = None
def guong():
    global _m
    if _m is None: _m = cKDTree(B[:NG]).query(B[:NG]*S)[1]
    return _m
def can_doi(D):
    """trung binh voi ban soi guong (cho toa do hoac do dich cua da mat)"""
    O = D.copy(); O[:NG] = (D[:NG]+D[guong()]*S)/2; return O
def cong_ma(X, F):
    O = can_doi(X); V = O[:NG]; b = B[:NG]; v = (np.abs(V[:, 0]) < .06) & (V[:, 1] < -.04) & (np.abs(V[:, 2]) < .07); k = [np.polyfit(b[v, i], V[v, i], 1) for i in (0, 2)]; by = b[:, 1]*(k[0][0]+k[1][0])/2; ax = np.abs(V[:, 0])
    f = (ax > .018) & (ax < .028) & (V[:, 1] < -.07); g = np.arange(-.075, .1, .004); h = np.array([np.median((V[:, 1]-by)[f & (np.abs(V[:, 2]-z) < .005)]) if (f & (np.abs(V[:, 2]-z) < .005)).sum() > 3 else np.nan for z in g]); ok = ~np.isnan(h); h = gaussian_filter1d(np.interp(g, g[ok], h[ok]), 2.5)
    d = by+np.interp(V[:, 2], g, h)-V[:, 1]; d = np.clip(d*1.4, 0, .024)*ss(.022, .044, ax)*ss(-.012, -.045, V[:, 1])*ss(-.062, -.030, V[:, 2])*ss(.100, .072, V[:, 2])
    a = np.zeros(len(X)); a[:NG] = d; a = mat_mieng.min_luoi(a, F, 14); O[:, 1] += a; print('cong ma: lui mm max', (a.max()*1e3).round(1)); return O
TAM = np.array([.0066, -.109, -.0042])                                       # tam mieng lo mui trai
def mui(X):
    O = X.copy()
    for sg in (1, -1):
        c = TAM*[sg, 1, 1]; d = X-c; r = np.sqrt((d[:, 0]/.0060)**2+(d[:, 1]/.0095)**2+(d[:, 2]/.0062)**2); w = np.exp(-(np.maximum(r-.75, 0)/.55)**2)*(np.arange(len(X)) < NG)*ss(0, .0030, X[:, 0]*sg); O[:, 0] += sg*.0010*w; O[:, 2] += (-.42*d[:, 2]+.0004)*w
    return O
def sau_mui(X, F, ao):
    """khoang cach theo luoi tu mieng lo vao trong"""
    v = np.where((np.abs(X[:, 0]) < .020) & (X[:, 1] < -.085) & (np.abs(X[:, 2]+.002) < .020) & (np.arange(len(X)) < NG))[0]; E = np.vstack([F[:, [i, (i+1) % 4]] for i in range(4)]+[F[:, [0, 2]], F[:, [1, 3]]]); E = E[np.isin(E, v).all(1) & (E[:, 0] != E[:, 1])]
    G = sp.coo_matrix((np.linalg.norm(X[E[:, 0]]-X[E[:, 1]], axis=1)+1e-9, (E[:, 0], E[:, 1])), (len(X),)*2).tocsr(); G = G.maximum(G.T); d = dijkstra(G, False, v[ao[v] > .42], min_only=True); o = np.zeros(len(X)); o[v] = np.minimum(np.where(np.isfinite(d[v]), d[v], .02), .02); return o
