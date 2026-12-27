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
    ph = goc(pos); b = s01(.32, .68, cv2.GaussianBlur(np.maximum(cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((9, 9))), 0), (0, 0), 15)); th, _ = cuc(pos, C1, B); g = np.clip(.5+.15*nhieu(th, 3100, 31)+.07*nhieu(th, 1300, 33)+.03*nhieu(th, 420, 32), .14, .86); r = cv2.GaussianBlur(np.maximum(cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((9, 9))), 0), (0, 0), 24); b = np.where((r > .02) & (r < .98), s01(g-.17, g+.17, r), b); k = s01(26, 40, ph); a = a*(1-k)+b*k; S = a.shape[1]; rn = np.random.default_rng(2)
    n = sum(np.abs(np.interp(np.arange(S), np.linspace(0, S, q), rn.normal(size=q)))*am for q, am in ((60, .03), (330, .035), (900, .03)))[None]; el = np.arctan2(pos[..., 2]-C1[2], np.hypot(pos[..., 0], pos[..., 1])); a = np.maximum(a, s01(.66, .86, el-n*(1-k))*m); _, lb, st, _ = cv2.connectedComponentsWithStats((a > .12).astype(np.uint8)); return a*np.r_[0, st[1:, 4] > 20000][lb]   # bo dom toc le trong vanh tai
def toi_da(o, pos, m, D, C1, B, ee):
    """da duoi toc va sat chan toc: toi dan theo tung soi, khong con ranh da sang / toc den. D: diem day tren mang toc"""
    p = pos[m]; d = cKDTree(D).query(p, workers=-1, distance_upper_bound=.02)[0]; d = np.minimum(d, 1); th, _ = cuc(p, C1, B); ph = goc(p); L = (.0052+.0010*nhieu(th, 420, 4)+.0016*nhieu(th, 1700, 5)).clip(.003, .0095); k = np.maximum(s01(.0034, .0012, d)*.9, s01(L+.0015, .0015, d)*.5)*s01(.86, 1.02, ee(p))*np.where(ph < 40, .85, 1); q = o[m]; o = o.copy(); o[m] = q*(1-k[:, None])+np.array([27, 24, 30])*k[:, None]; return o
def lo_mui(o, m, kin, sau=(66, 66, 116)):
    """kin: do thoang tai tung diem mau (chi vung mui, noi khac = 1)"""
    w = m.astype(np.float32); kin = cv2.GaussianBlur(kin.astype(np.float32)*w, (0, 0), 10)/np.maximum(cv2.GaussianBlur(w, (0, 0), 10), 1e-3); k = (s01(.62, .10, kin)*m)[..., None]*.86; g = np.array(sau)*(.42+.95*s01(.05, .55, kin))[..., None]; return o*(1-k)+np.minimum(o, g)*k
