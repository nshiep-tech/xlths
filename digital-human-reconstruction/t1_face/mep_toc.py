"""Mep toc, hoa toc quanh bui, lo mui. Goi tu bake.py.
   Phan toc giua hai ben dau va bui KHONG co trong anh mau nao: ve soi chay ve phia bui, tong mau lay tu toc trong anh."""
import numpy as np, cv2
from scipy.spatial import cKDTree
s01 = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
un = lambda v: v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-12)
goc = lambda p: np.abs(np.degrees(np.arctan2(p[..., 0], -(p[..., 1]-.01))))
def cuc(p, C1, B):
    """toa do cuc quanh truc dau -> bui: soi toc nam doc theo th = hang so"""
    d = un(p-C1); a = un(B-C1); e1 = un(np.cross(a, [0, 0, 1.])); e2 = np.cross(e1, a); rho = np.arccos(np.clip(d@a, -1, 1)); th = np.arctan2(d@e1, d@e2); return th+.05*np.sin(rho*5+2*np.sin(th*2)), rho
def nhieu(th, n, k): v = np.random.default_rng(k).normal(size=n); x = (th/(2*np.pi) % 1)*n; i = np.floor(x).astype(int); f = x-i; f = f*f*(3-2*f); return v[i % n]*(1-f)+v[(i+1) % n]*f
def soi_ve_bui(o, a, pos, m, C1, B):
    """thay mang mau bi keo dan bang soi toc hoi tu ve tam bui B; vien mep toc cung dung mau nay de khong dinh mau da"""
    th, rho = cuc(pos, C1, B); S = np.zeros(rho.shape, np.float32); lv = np.log2(np.maximum(np.sin(rho), .06)/.06)       # so soi tang theo chu vi, soi khong bi to ra
    for q, am in ((0, 1.), (1.6, .8), (-1.6, .5)):
        for k in range(6): w = np.clip(1-np.abs(lv-k), 0, 1); S += (am*w*nhieu(th, int(70*2**(k+q)), 10*k+int(q*3)+9)*(1+.35*np.sin(rho*(9+k)+nhieu(th, 40, 90+k)*3))).astype(np.float32)
    S /= S[m].std()+1e-6; ph = goc(pos); z = pos[..., 2]; g = o[m & (ph > 60) & (ph < 100) & (z > .03)]; L = g.mean(1); tb, ds = np.median(g, 0), np.std(np.log(np.maximum(L, 4)))
    c = tb*(.85+.22*np.exp(-((rho-.95)/.2)**2))[..., None]*np.exp(np.clip(S, -2.4, 2.4)*min(ds, .42)*.62)[..., None]
    k = np.maximum(s01(100, 126, ph)*s01(-.004, .022, z), s01(1.12, 1.32, np.arctan2(z-C1[2], np.hypot(pos[..., 0], pos[..., 1])))*s01(20, 60, ph)); r = 41; v = 1-cv2.GaussianBlur(cv2.erode((a > .6).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))).astype(np.float32), (0, 0), 12)
    k = np.maximum(k, v*s01(34, 48, ph))[..., None]*m[..., None]; return o*(1-k)+c*k
def mep(a, pos, m, C1, B):
    """mep mang toc: bo rach, giu duong vien; tran: mep soi thay vi cat thang"""
    ph = goc(pos); b = s01(.32, .68, cv2.GaussianBlur(np.maximum(cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((9, 9))), 0), (0, 0), 15)); th, _ = cuc(pos, C1, B); g = np.clip(.5+.15*nhieu(th, 3100, 31)+.07*nhieu(th, 1300, 33)+.03*nhieu(th, 420, 32), .14, .86); r = cv2.GaussianBlur(np.maximum(cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((9, 9))), 0), (0, 0), 24); g2 = np.clip(.5+.045*nhieu(th, 3100, 31)+.03*nhieu(th, 1300, 33)+.02*nhieu(th, 420, 32), .3, .7); b = np.where((r > .02) & (r < .98), s01(g2-.34, g2+.34, r), b); k = s01(26, 40, ph); a = a*(1-k)+b*k; S = a.shape[1]; rn = np.random.default_rng(2)
    n = sum(np.abs(np.interp(np.arange(S), np.linspace(0, S, q), rn.normal(size=q)))*am for q, am in ((60, .03), (330, .035), (900, .03)))[None]; el = np.arctan2(pos[..., 2]-C1[2], np.hypot(pos[..., 0], pos[..., 1])); a = np.maximum(a, s01(.66, .86, el-n*(1-k))*m); _, lb, st, _ = cv2.connectedComponentsWithStats((a > .12).astype(np.uint8)); return a*np.r_[0, st[1:, 4] > 20000][lb]   # bo dom toc le trong vanh tai
def toi_da(o, pos, m, D, C1, B, ee):
    """da duoi toc va sat chan toc: toi dan theo tung soi, khong con ranh da sang / toc den. D: diem day tren mang toc"""
    p = pos[m]; d = cKDTree(D).query(p, workers=-1, distance_upper_bound=.02)[0]; d = np.minimum(d, 1); th, _ = cuc(p, C1, B); ph = goc(p); xa = s01(40, 75, ph); L = (.0052+.0010*nhieu(th, 420, 4)+.0016*nhieu(th, 1700, 5)).clip(.003, .0095)*(1-xa)+xa*(.0055+.0012*nhieu(th, 420, 4)+.0055*np.abs(nhieu(th, 3300, 5))**1.6).clip(.004, .018); k = np.maximum(s01(.0034, .0012, d)*.9, s01(L+.0015, .0015, d)*.5)*s01(.86, 1.02, ee(p)); k = np.maximum(k, .5*s01(.0075, 0, d)*s01(.86, 1.02, ee(p))*xa)*np.maximum(s01(50, 68, ph), s01(.088, .1, p[:, 2])*.85); q = o[m]; o = o.copy(); o[m] = q*(1-k[:, None])+np.array([27, 24, 30])*k[:, None]; return o
def sau_tai(sk, ee):
    """vung da sau tai, chan toc sau tai: anh khong thay, hai manh UV to bu khac tong nen lo ranh. Noi suy mau theo vi tri 3D tu da sach xung quanh, dung chung cho ca hai manh"""
    def vung(p, gay): ph = goc(p); c = np.maximum(s01(-.085, -.06, p[:, 2]), s01(112, 128, ph))*s01(.075, .06, p[:, 2])*((np.abs(p[:, 0]) > .02) | (p[:, 1] > .03)); return c*(s01(70, 78, ph) if gay else s01(88, 98, ph)*s01(1., 1.12, ee(p)))
    P, C = [], []; rn = np.random.default_rng(4)
    for n, (o, pos, m) in [('mat', sk['mat'])]:
        q = cv2.GaussianBlur(o.astype(np.float32), (0, 0), 5)[m]; p = pos[m]; ph = goc(p); g = (vung(p, n == 'gay') < .02) & (ph > 74) & (ph < 112) & (p[:, 2] > -.115) & (p[:, 2] < .03) & (ee(p) > 1.15) & (q.mean(1) > 120); i = np.where(g)[0]; i = rn.choice(i, min(len(i), 9000), replace=False); P.append(p[i]); C.append(q[i])
    P, C = np.vstack(P*2), np.vstack(C*2); P[len(P)//2:] *= [-1, 1, 1]; t = cKDTree(P); nz = np.random.default_rng(6)
    for n, (o, pos, m) in sk.items():
        p = pos[m]; w = vung(p, n == 'gay'); j = np.where(w > .002)[0]; e, cum = np.unique(np.round(p[j]/.002).astype(int), axis=0, return_inverse=True); d, k = t.query(e*.002, 900, workers=-1); g = np.exp(-(d-d[:, :1])/.016); c = (C[k]*g[..., None]).sum(1)/g.sum(1)[:, None]
        T2 = cKDTree(e*.002); dd, kk = T2.query(p[j], 8, workers=-1); gg = np.exp(-(dd/.0022)**2)+1e-9; c = (c[kk]*gg[..., None]).sum(1)/gg.sum(1)[:, None]; h = cv2.GaussianBlur(nz.normal(size=m.shape).astype(np.float32), (0, 0), 1.3)[m][j]*4; x = o.astype(np.float32).copy(); y = x[m]; y[j] = y[j]*(1-w[j, None])+(c*.95+h[:, None])*w[j, None]; x[m] = y; sk[n] = (x, pos, m)
def khoe_moi(o, pos, m, proj, p, RL):
    """hai dom den o khoe moi in san trong anh: keo dan ra khi ha mieng, cuoi. Lam nhat, giu mot vet nho ngay khoe.  le: vet toi trong anh lech so voi moc (px)"""
    Q = proj(pos.reshape(-1, 3), p)[0]; L = o.astype(np.float32).mean(2); M = (s01(128, 145, L)*m).astype(np.float32); c = cv2.GaussianBlur(o.astype(np.float32)*M[..., None], (0, 0), 24)/np.maximum(cv2.GaussianBlur(M, (0, 0), 24), 1e-3)[..., None]; w = 0
    for i, sg, le in ((61, -1, 1), (291, 1, -9)): x = (Q[:, 0]-RL[i, 0]-le)*sg; y = Q[:, 1]-RL[i, 1]; w = np.maximum(w, .85*np.exp(-((x-9)/np.where(x > 9, 22, 11))**2-(y/20)**2))
    w = (w.reshape(m.shape)*(pos[..., 1] < -.05)*m)[..., None]; return o*(1-w)+np.maximum(o, c)*w
def lo_mui(o, m, kin, pos, sau):
    """long mui: toi dan theo do kin cua khoi 3D (kin: 0 kin, 1 thoang), khong dung bong mui in san trong anh vi no lech voi lo that"""
    w = (np.hypot(pos[..., 0]/.021, (pos[..., 2]+.001)/.0125) < 1)*(pos[..., 1] < -.085)*m; o = o.astype(np.float32); c = cv2.morphologyEx(o, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))); c = cv2.GaussianBlur(c, (0, 0), 9); w1 = cv2.GaussianBlur((w*s01(6, 20, (c-o).mean(2))).astype(np.float32), (0, 0), 4)[..., None]; o = o*(1-w1)+c*w1
    d = cv2.GaussianBlur((sau*1e3*m).astype(np.float32), (0, 0), 2); g = np.stack([np.interp(d, [0, 1.5, 4, 8, 14], c_) for c_ in ((150, 104, 62, 36, 22), (152, 98, 56, 32, 20), (206, 166, 104, 58, 32))], -1)      # nau do o mieng lo, toi dan vao trong, theo mau doc tu anh truoc
    k = (s01(.95, .45, kin)*.35+.65*s01(.1, 1.6, d))[..., None]*(np.hypot(pos[..., 0]/.021, (pos[..., 2]+.001)/.0135) < 1)[..., None]*(pos[..., 1] < -.085)[..., None]*m[..., None]; k = np.maximum(k, (s01(1.2, 2.4, d)*m)[..., None]); return o*(1-k)+np.minimum(o, g)*k
def vet_moi(o, pos, m, duoi, proj, p, RL, im):
    """vach toi va cham rang giua hai moi trong anh bi in len moi: phan moi khuat sau vach lay van moi that, phan chieu qua mep, toi dan vao trong.  duoi: 1 = moi duoi (di theo ham), 0 = moi tren"""
    Q = proj(pos.reshape(-1, 3), p)[0]; ix = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308]; a = RL[ix]; b = RL[[78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308]]; j = np.argsort(a[:, 0]); x0, x1 = a[:, 0].min(), a[:, 0].max(); x, y = Q[:, 0], Q[:, 1]; t = np.clip((x-x0)/(x1-x0), 0, 1); le = 1.*np.clip(np.sin(np.pi*t), 0, 1)**.5
    yu, yl = np.interp(x, a[j, 0], a[j, 1])-le, np.interp(x, b[j, 0], b[j, 1])+le; d = duoi.ravel() > .5; s = np.where(d, yl-y, y-yu); cao = np.minimum(np.abs(s)+3.5, 1.5+11*np.sin(np.pi*t)**.7); my = np.where(d, yl+cao, yu-cao); f = lambda q: q.reshape(m.shape).astype(np.float32); c = cv2.remap(im.astype(np.float32), f(x), f(my), cv2.INTER_CUBIC)
    w = f(s01(-2.5, 1.5, s)*s01(26, 22, np.abs(s))*s01(x0-1, x0+9, x)*s01(x1+1, x1-9, x))*(pos[..., 1] < -.06)*(np.abs(pos[..., 2]+.047) < .02)*m; w = np.maximum(w, f(np.exp(-(s/2.6)**2)*s01(x0-2, x0+6, x)*s01(x1+2, x1-6, x))*(pos[..., 1] < -.06)*(np.abs(pos[..., 2]+.047) < .02)*m); k = f((1-.62*s01(1, 15, s))*(1-np.where(d, .5, .25)*np.exp(-((s-.8)/2.2)**2))); c = c*np.stack([k**1.15, k**1.15, k], -1); w = w[..., None]; return o*(1-w)+c*w
def trong_mieng(o, pos, m):
    """mang trong khoang mieng (thuoc manh UV cua co) von bi to mau da: to do sam, cang sau cang toi"""
    k = (s01(.052, .046, np.abs(pos[..., 0])+.6*np.maximum(pos[..., 1]+.03, 0))*s01(.004, -.002, pos[..., 1])*s01(-.088, -.084, pos[..., 2])*s01(.022, .016, pos[..., 2])*m)[..., None]; t = s01(-.095, -.055, pos[..., 1])[..., None]; return o*(1-k)+(np.array([74, 66, 142])*(1-t)+np.array([20, 16, 40])*t)*k
