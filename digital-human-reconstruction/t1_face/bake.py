"""Gop 3 anh thanh MOT lop mau co dinh tren luoi (hoa nhieu tang), xuat GLB co san anh sang (unlit)."""
from grid_render import *
import khoi_mat
from scipy.spatial import cKDTree
import json, struct, mep_toc, mat_mieng, long_mi, lay_bieu_cam, nhan_cau, mi_mat
s01 = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def pull(im, m, n=10):
    """lap vung trong bang trung binh co mat na tu min den tho"""
    ims, ms = [im*m[..., None]], [m]
    for _ in range(n):
        if min(ims[-1].shape[:2]) < 4: break
        ims.append(cv2.pyrDown(ims[-1])); ms.append(cv2.pyrDown(ms[-1]))
    o = ims[-1]/np.maximum(ms[-1], 1e-6)[..., None]
    for a, b in zip(ims[-2::-1], ms[-2::-1]): u = cv2.pyrUp(o, dstsize=a.shape[1::-1]); t = np.clip(b, 0, 1)[..., None]; o = np.where(b[..., None] > 1e-4, a/np.maximum(b, 1e-4)[..., None], 0)*t+u*(1-t)
    return o
def multiband(ims, ws, L=6):
    ws = np.stack(ws)+1e-8; ws /= ws.sum(0); out = None
    for im, w in zip(ims, ws):
        gw = [w.astype(np.float32)]; gi = [im.astype(np.float32)]
        for _ in range(L): gw.append(cv2.pyrDown(gw[-1])); gi.append(cv2.pyrDown(gi[-1]))
        lp = [gi[i]-cv2.pyrUp(gi[i+1], dstsize=gi[i].shape[1::-1]) for i in range(L)]+[gi[-1]]; lp = [a*b[..., None] for a, b in zip(lp, gw)]; out = lp if out is None else [a+b for a, b in zip(out, lp)]
    o = out[-1]
    for a in out[-2::-1]: o = cv2.pyrUp(o, dstsize=a.shape[1::-1])+a
    return o
CL = {v: clean(v) for v in PO}
def nobrow(v):
    o = np.ones((1254, 1254), np.float32)
    if v != 'left':
        for g in (BROW[0], BROW[1], EYEI[:16], EYEI[16:]): t = np.zeros_like(o); cv2.fillConvexPoly(t, cv2.convexHull((RL if v == 'front' else RQ)[g].astype(np.int32)), 1); o *= 1-cv2.dilate(t, np.ones((19, 19)))
    return o
brow_ = {v: nobrow(v) for v in PO}
AD = {v: (cv2.dilate(raw[v][0]*brow_[v], np.ones((29, 29) if v == 'front' else (15, 15)))*s01(.6, .9, raw[v][1])).astype(np.float32) for v in PO}
BK = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ref/back_right.png'))[:, :624].astype(np.float32); BL = cv2.cvtColor(BK.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); BA = np.clip((165-BL[..., 0])/75, 0, 1)
_h = lambda im, m: np.median(im[m], 0); GH = _h(ref['left'].astype(np.float32), np.pad(np.ones((300, 300), bool), ((250, 704), (500, 454))))/np.maximum(_h(BK, np.pad(np.ones((250, 300), bool), ((400, 604), (160, 164)))), 1); GS = _h(ref['left'].astype(np.float32), np.pad(np.ones((80, 120), bool), ((860, 314), (600, 534))))/_h(BK, np.pad(np.ones((60, 160), bool), ((770, 424), (230, 234)))); print('can mau sau', GH.round(2), GS.round(2))
def backsrc(pt, nn, hair, bun):
    x, z = pt[:, 0], pt[:, 2]
    if bun: mx = 326-x/.060*132; my = np.interp(z, [.012, .156], [380, 146])
    else: mx = 317-2230*x; my = np.interp(z, [-.30, -.149, -.112, -.044, .012, .156, .194], [1400, 1000, 850, 690, 385, 140, 100])
    if hair and not bun:                                                # xoa hinh bui toc in tren da dau: keo toc quanh bui vao
        ux, uy = (mx-326)/145, (my-262)/128; e = np.hypot(ux, uy)+1e-6; g = np.where(e < 1.22, (1.22+(1.22-e)*.55)/e, 1); mx, my = np.where(e < 1.22, np.clip(326+ux*g*145, 175, 475), mx), np.where(e < 1.22, np.maximum(262+uy*g*128, 170), my)
    a = remap(BA, mx, my); col = remap(BK, mx, my, cv2.INTER_CUBIC, 0, cv2.BORDER_REPLICATE)*(GH if hair else GS).clip(.6, 1.5); b = remap(BL[..., 2], mx, my)
    inn = (mx > 2)*(mx < 621)*(my > 2)*(my < 1000)*s01(.1, .4, nn[:, 1]); return col, a, inn*(s01(.45, .75, a) if hair else (1-s01(.1, .35, remap(cv2.dilate(BA, np.ones((9, 9))), mx, my)))*s01(129, 133, b)), inn
def bake(uvc, vid, S, hair, bun=False):
    """uvc: (nt,3,2) toa do UV; vid: (nt,3) dinh"""
    n = len(uvc); P = uvc.reshape(-1, 2)*[S, -S]+[0, S]; v = vid.ravel(); zb, G = zbuf(P, np.zeros(3*n), np.arange(3*n).reshape(n, 3), np.c_[V[v], Nn[v]], S); m = zb < 1e8; pt, nn = G[m][:, :3], un(G[m][:, 3:]); ims, ws, als = [], [], []
    phi = np.degrees(np.arctan2(nn[:, 0], -nn[:, 1])) if bun else np.degrees(np.arctan2(pt[:, 0], -(pt[:, 1]-.01))); Pe = proj(pt*np.where(pt[:, :1] < 0, [[-1, 1, 1]], [[1, 1, 1]]), PO['left'])[0]; tai_ = 0 if hair else s01(1.35, 1.1, np.hypot((Pe[:, 0]-680)/68, (Pe[:, 1]-556)/104)); wb = s01(*((112, 142) if bun else (102, 128)), np.abs(phi))*(1-tai_)            # 0 = chinh dien, + = ben trai nhan vat
    full = lambda x: (lambda o: (o.__setitem__(m, x), o)[1])(np.zeros((S, S)+x.shape[1:], np.float32)); g0 = None
    for s in sorted(SRC, key=lambda s: (s['v'] != 'front', s['mir'])):
        sg = np.array([-1, 1, 1]) if s['mir'] else np.ones(3); ph = -phi if s['mir'] else phi; Q, dq = proj(pt*sg, PO[s['v']]); R = Ro.from_rotvec(PO[s['v']][:3]).as_matrix(); c = (un(C0+R.T@np.array([0, -DIST, 0])-pt*sg)*(nn*sg)).sum(1); mx, my = Q[:, 0], Q[:, 1]
        vis = np.clip((remap(s['zs' if hair else 'zk'], mx, my, 1, 1e9)+(.008 if hair else .0035)-dq)/(.006 if hair else .002), 0, 1); inn = (Q > 1).all(1) & (Q < 1252).all(1)
        if not hair: ox, oy = [remap(s['off'][..., k], mx, my) for k in (0, 1)]; mx, my = mx+ox, my+oy
        f = np.clip((remap(s['fg'], mx, my)-.6)*2.5, 0, 1); a = remap(s['a'], mx, my); col = remap(s['im'] if s['v'] == 'front' else CL[s['v']], mx, my, cv2.INTER_CUBIC, 0, cv2.BORDER_REPLICATE)
        lo = s01(*((2, 9) if hair else (28, 45)), np.abs(ph)); tp = s01(.120, .130, pt[:, 2]) if hair and not bun else 0; lo = lo*(1-tp)+s01(14, 26, np.abs(ph))*tp; lo = np.maximum(lo, 1-tp) if hair and not bun else lo; hi = np.maximum(s01(*((26, 40) if hair else (58, 72)), np.abs(ph)), tai_); w = {'front': 1-lo, 'quarter': lo*(1-hi)*(ph > 0), 'left': hi*(ph > 0)*(1-wb)}[s['v']]
        ok = vis*inn*f*s01(.12, .4, c)*(s01(.45, .75, a) if hair else 1-s01(.12, .4, remap(AD[s['v']], mx, my))); lab = cv2.cvtColor((col.clip(0, 255)/255).astype(np.float32)[None], cv2.COLOR_BGR2LAB)[0]; far = s01(35, 45, np.abs(phi))
        if hair: ok = ok*(1-far*s01(40, 52, lab[:, 0]))                # bo dom sang o vien toc
        else: ok = ok*(1-np.maximum(far, s01(-.05, -.06, pt[:, 2]))*(1-s01(1, 5, lab[:, 2])))      # bo mau ao va nen
        I, M = full(col), full(ok); als.append((full(a), full(w*vis*inn*s01(.08, .3, c)*f)))
        if g0 is not None:                                              # can mau theo anh truoc o vung chung
            k = np.minimum(M, g0[1]) > .6
            if k.sum() > 400: I *= np.clip(np.median(g0[0][k], 0)/np.maximum(np.median(I[k], 0), 1), .8, 1.25)
        else: g0 = (I, M)
        F = pull(I, M)
        if not hair:                                                    # bo chenh sang toi giua cac anh: ep mau nen theo anh truoc
            b_ = cv2.GaussianBlur(F, (0, 0), S/22)
            if s['v'] == 'front': low = b_; cf = np.clip(cv2.GaussianBlur(M, (0, 0), S/22)*2.5, 0, 1)[..., None]
            else: F = F*(1+(np.clip(low/np.maximum(b_, 1), .7, 1.4)-1)*cf)
        ims.append(F); ws.append(M*(full(w)+2e-3))
    cb, ab, ob, ib = backsrc(pt, nn, hair, bun); M = full(ob); ims.append(pull(full(cb), M)); ws.append(M*full(wb)); als.append((full(ab), full(wb*ib)))
    W_ = sum(ws); best = multiband(ims, ws); t = np.clip(W_*400, 0, 1); base = pull(best, t*m); o = pull(best*t[..., None]+base*(1-t[..., None]), cv2.erode(m.astype(np.float32), np.ones((3, 3))))
    A_ = sum(a*w for a, w in als); wa = sum(w for _, w in als); al = np.where(wa > 1e-3, A_/np.maximum(wa, 1e-3), full((pt[:, 1] > .0).astype(np.float32))); return o.clip(0, 255), al.astype(np.float32), full(pt), m
def dark(o, w, top=58):
    l = cv2.GaussianBlur(o.astype(np.float32).mean(2), (0, 0), 1.5); g = np.where(l > top*.6, (top*.6+(l-top*.6)*.18)/np.maximum(l, 1), 1); return o*(1-w[..., None]*(1-g[..., None]))
def reflect(o, t0, c, gain):
    """phia sau chua co anh: soi guong van toc tu hai ben (tam)"""
    S = o.shape[1]; t = (np.arange(S)+.5)/S; d = (t-c+.5) % 1-.5; h = np.abs(d); e = np.where(h < t0, t0+(t0-h)*gain, h); src = ((c+np.sign(d)*e) % 1)*S-.5; w = s01(t0*1.12, t0*.98, h)[None, :, None]
    mx, my = np.meshgrid(src.astype(np.float32), np.arange(o.shape[0], dtype=np.float32)); return o*(1-w)+cv2.remap(o.astype(np.float32), mx, my, 1, borderMode=cv2.BORDER_WRAP)*w
AD['front'] *= (lambda y, x: np.maximum(s01(500, 545, y)+s01(378, 352, y), s01(62, 88, np.abs(x-627))))(*np.mgrid[0:1254, 0:1254]).astype(np.float32)      ; AD['front'] = np.maximum(AD['front'], (lambda y, x: s01(355, 375, y)*s01(468, 450, y)*s01(66, 92, np.abs(x-627)))(*np.mgrid[0:1254, 0:1254])).astype(np.float32)   # duoi long may: lay tu anh chech
# tran: giu nguyen anh, toc noi nam de len
def sach(o, pos, m, S):
    """co, gay, ma: xoa day chuyen va soi toc con in tren da, san phang mang toi do ghep anh"""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]; ph = np.abs(np.degrees(np.arctan2(x, -(y-.01)))); q_ = int(S*.022)|1; el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (q_, q_)); o = o.astype(np.float32)
    Pq, _ = proj(np.stack([np.abs(x), y, z], -1).reshape(-1, 3), PO['left']); ee = np.hypot((Pq[:, 0]-680)/72, (Pq[:, 1]-556)/108).reshape(x.shape)
    w = np.maximum(np.maximum(s01(-.078, -.088, z), s01(-.030, -.042, z)*s01(70, 85, ph)), s01(50, 60, ph)*s01(.035, .02, z)*s01(1., 1.15, ee)*(y < .02))*m; c = cv2.GaussianBlur(cv2.morphologyEx(cv2.morphologyEx(o, cv2.MORPH_CLOSE, el), cv2.MORPH_OPEN, el), (0, 0), S/300); o = o*(1-w[..., None])+c*w[..., None]
    w = np.maximum(s01(-.055, -.075, z), s01(26, 38, ph)*s01(.032, .018, z)*s01(1., 1.15, ee)*(y < .02)).astype(np.float32)*m*(ph < 175); w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), S/200)*m
    M = w+1e-4; nb = lambda sg: cv2.GaussianBlur(o*M[..., None], (0, 0), sg)/cv2.GaussianBlur(M.astype(np.float32), (0, 0), sg)[..., None]; return o+(nb(S/12)-nb(S/75))*(w*.85)[..., None]
def deuda(sk0):
    """da deu mau: gom mau sach cua mat+gay+co len mot ban do tru (goc, cao) chung, lam min, tra lai. Mat, may, mui, moi, tai giu nguyen anh."""
    H, Wd = 480, 1440; z0, z1 = -.20, .16; A = np.zeros((H, Wd, 3)); B = np.zeros((H, Wd)); ix = {}; keep = {}
    pf = np.zeros((1254, 1254), np.float32)
    for g, d in ((EYEI[:16], 45), (EYEI[16:], 45), (BROW[0], 25), (BROW[1], 25), (list(range(468)), 0)):
        if d: t = np.zeros((1254, 1254), np.uint8); cv2.fillConvexPoly(t, cv2.convexHull(RL[g].astype(np.int32)), 1); pf = np.maximum(pf, cv2.dilate(t, np.ones((d, d))))
    nose = np.array([168, 98, 327, 2, 129, 358]); lip = np.array([61, 291, 0, 17, 40, 270, 91, 321])
    for g, d in ((nose, 25), (lip, 41)): t = np.zeros((1254, 1254), np.uint8); cv2.fillConvexPoly(t, cv2.convexHull(RL[g].astype(np.int32)), 1); pf = np.maximum(pf, cv2.dilate(t, np.ones((d, d))))
    pf = cv2.GaussianBlur(pf, (0, 0), 9)
    for n, (o, pos, m) in sk0.items():
        p = pos[m]; ph = np.degrees(np.arctan2(p[:, 0], -(p[:, 1]-.01))); u = ((ph+180)/360*Wd).clip(0, Wd-1); v = ((z1-p[:, 2])/(z1-z0)*H).clip(0, H-1); ix[n] = (u, v, ph); Q = proj(p, PO['front'])[0]; Pe = proj(p*np.where(p[:, :1] < 0, [[-1, 1, 1]], [[1, 1, 1]]), PO['left'])[0]; ear = s01(1.22, 1.04, np.hypot((Pe[:, 0]-680)/68, (Pe[:, 1]-556)/104))*(np.abs(p[:, 0]) > .05); fr = s01(38, 24, np.abs(ph))*s01(-.075, -.06, p[:, 2])*.8; keep[n] = np.maximum(np.maximum(remap(pf, Q[:, 0], Q[:, 1])*(p[:, 1] < -.02), ear), fr*(1-s01(zpx(392), zpx(380), p[:, 2])))
        c = o[m]; lab = cv2.cvtColor((c.clip(0, 255)/255).astype(np.float32)[None], cv2.COLOR_BGR2LAB)[0]; L0 = np.median(lab[:, 0]); g_ = ((lab[:, 0] > 70) & (lab[:, 1] > 1) & (lab[:, 2] > 3) & (np.maximum(ear, remap(pf, Q[:, 0], Q[:, 1])*(p[:, 1] < -.02)) < .3)).astype(float); k = v.astype(int)*Wd+u.astype(int); B += np.bincount(k, g_, H*Wd).reshape(H, Wd)
        for j in range(3): A[..., j] += np.bincount(k, g_*c[:, j], H*Wd).reshape(H, Wd)
    I = (A/np.maximum(B, 1)[..., None]).astype(np.float32); K = (B > 0).astype(np.float32); med = lambda sg, w: cv2.GaussianBlur(I*w[..., None], (0, 0), sg)/np.maximum(cv2.GaussianBlur(w, (0, 0), sg), 1e-5)[..., None]
    for _ in range(4): lo = med(50, K); K = K*(np.abs(I-lo).max(2) < 17)               # loai soi toc, not mo, mang toi
    lo = cv2.GaussianBlur(pull(med(9, K)*(cv2.GaussianBlur(K, (0, 0), 9) > .15)[..., None], (cv2.GaussianBlur(K, (0, 0), 9) > .15).astype(np.float32)).astype(np.float32), (0, 0), 18); L_ = cv2.cvtColor((lo/255).clip(0, 1), cv2.COLOR_BGR2LAB); tg = np.median(L_[200:300, 600:840].reshape(-1, 3), 0); L_ = L_+(tg-L_)*np.array([.12, .15, .1]); lo = cv2.cvtColor(L_.astype(np.float32), cv2.COLOR_LAB2BGR)*255; cv2.imwrite(W+'/tru.png', lo)
    rn = np.random.default_rng(3)
    for n, (o, pos, m) in sk0.items():
        u, v, ph = ix[n]; c = remap(lo.astype(np.float32), u, v, 1, 0, cv2.BORDER_REPLICATE); sh = m.shape; nz = cv2.GaussianBlur(rn.normal(size=sh).astype(np.float32), (0, 0), 1.3)*4.; c = c+nz[m][:, None]; k = np.zeros(sh, np.float32); k[m] = keep[n]; k = k[m][:, None]; o = o.astype(np.float32).copy(); o[m] = o[m]*k+c*(1-k); sk0[n] = (pull(o, cv2.erode(m.astype(np.float32), np.ones((3, 3)))), pos, m)
def deu_ma(t, m, luc=.75):
    """hai ma: sang toi rong con sot lai tu ba anh (dai xam giua ma va ham) keo ve muc chung cua ma, giu nguyen van da nho"""
    q = t.shape[0]/800.; w = np.zeros(t.shape[:2], np.float32)
    for f in (lambda x: x, lambda x: 800-x): cv2.fillPoly(w, [np.array([[f(x)*q, y*q] for x, y in ((505, 262), (560, 262), (690, 262), (715, 400), (690, 540), (600, 575), (515, 545), (512, 400), (500, 330))], np.int32)], 1)
    w *= m; tb = lambda s: cv2.GaussianBlur(t*w[..., None], (0, 0), s*q)/np.maximum(cv2.GaussianBlur(w, (0, 0), s*q), 1e-3)[..., None]
    return t+(tb(75)-tb(11))*(cv2.GaussianBlur(cv2.erode(w, np.ones((int(24*q),)*2)), (0, 0), 9*q)*luc)[..., None]
def mau_chinh(n, o, pos, m):
    """lop mau da do PyTorch giai tu ca ba anh; vung mat, moi, lo mui giu ban lay thang tu anh truoc (can lai mau nen)"""
    t = cv2.imread(f'{CHINH}/tex_{n}.jpg').astype(np.float32); t = cv2.resize(t, o.shape[1::-1], interpolation=cv2.INTER_CUBIC); o = o.astype(np.float32)
    if n != 'mat': return pull(t, cv2.erode(m.astype(np.float32), np.ones((3, 3))))
    g = np.zeros((1254, 1254), np.uint8)
    for ix, d in ((EYEI[:16], 81), (EYEI[16:], 81), (np.array([61, 291, 0, 17, 40, 270, 91, 321]), 57), (np.array([98, 327, 2, 1, 64, 294]), 45)): h = np.zeros_like(g); cv2.fillConvexPoly(h, cv2.convexHull(RL[ix].astype(np.int32)), 1); g |= cv2.dilate(h, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d)))
    Q = proj(pos.reshape(-1, 3), PO['front'])[0]; Pe = proj(np.abs(pos.reshape(-1, 3)*[1, 0, 0])+pos.reshape(-1, 3)*[0, 1, 1], PO['left'])[0]; net = g.copy()   # soi toc roi con sot tren ma, co: dong lai (chua may, mui, moi, tai, not ruoi)
    for ix, d in ((BROW[0], 31), (BROW[1], 31), (np.array([98, 327, 2, 129, 358, 168]), 31), (np.array([61, 291, 0, 17]), 41)): h = np.zeros_like(g); cv2.fillConvexPoly(h, cv2.convexHull(RL[ix].astype(np.int32)), 1); net |= cv2.dilate(h, np.ones((d, d)))
    cv2.circle(net, (776, 596), 16, 1, -1); net = np.maximum(remap(net.astype(np.float32), Q[:, 0], Q[:, 1])*(pos[..., 1].ravel() < 0), np.hypot((Pe[:, 0]-680)/72, (Pe[:, 1]-556)/108) < 1.15).reshape(m.shape); c = cv2.morphologyEx(t, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))); w = cv2.GaussianBlur((s01(2.5, 6, cv2.GaussianBlur(c-t, (0, 0), 1).mean(2))*(1-net)*m).astype(np.float32), (0, 0), 1.5)[..., None]; t = t*(1-w)+cv2.GaussianBlur(c, (0, 0), 4)*w
    g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 10); k = remap(g, Q[:, 0], Q[:, 1]).reshape(m.shape)*(pos[..., 1] < -.02)*m; b = lambda i: cv2.GaussianBlur(i*w[..., None], (0, 0), 30)/np.maximum(cv2.GaussianBlur(w, (0, 0), 30), 1e-3)[..., None]; w = (m*((k > .02) & (k < .6))).astype(np.float32); r = np.clip(b(t)/np.maximum(b(o), 1), .8, 1.25); r = np.where(cv2.GaussianBlur(w, (0, 0), 30)[..., None] > .01, r, 1)
    t = deu_ma(t, m)
    return pull(t*(1-k[..., None])+o*r*k[..., None], cv2.erode(m.astype(np.float32), np.ones((3, 3))))
def soi():
    """lon toc ru truoc mat: tung soi ong manh theo duong ve tu anh truoc (toa do anh thu 700 px)"""
    from look_geo import unproj
    TK_ = T[(L_[T[:, 0]] < .5)]; zb = {}; P, d = proj(V, PO['front']); zk, _ = zbuf(P, d, T, np.zeros((len(V), 1)), 1254); zk = np.where(zk > 1e8, np.nan, zk); rn = np.random.default_rng(7); Vs, Ts, Us = [], [], []; f = 1254/700.; o = 0
    L0_ = [([(338, 112), (296, 150), (250, 200), (220, 255), (203, 310), (198, 360), (214, 410), (240, 462)], 95, 12, .5), ([(326, 118), (276, 160), (228, 215), (198, 275), (184, 335), (186, 390), (208, 445), (238, 508)], 60, 10, .5), ([(330, 118), (290, 160), (258, 204), (234, 246), (217, 288)], 50, 10, .6), ([(338, 122), (318, 168), (296, 206), (274, 236)], 14, 9, .5)]   # nua trai anh
    R0_ = [([(362, 112), (402, 150), (446, 200), (476, 252), (495, 308), (500, 360), (484, 412), (458, 462)], 95, 12, .5), ([(374, 118), (424, 160), (470, 215), (500, 275), (516, 335), (512, 388), (488, 442), (452, 508)], 60, 10, .5), ([(370, 118), (410, 160), (442, 204), (466, 246), (482, 288)], 50, 10, .6), ([(360, 122), (380, 168), (402, 206), (424, 236)], 14, 9, .5)]
    G = L0_+R0_; NS = 18
    from scipy.interpolate import make_interp_spline
    zl = lambda r: (lambda q: (q, PO['left'][5]))(proj(np.array([[.07, 0, zpx(r)]]), PO['left'])[0][0, 0]); rows = np.array([200, 300, 385, 450, 520, 590, 800, 1000]); want = np.array([300, 335, 400, 480, 530, 548, 545, 540.]); yr = np.array([(w_-zl(r)[0])/zl(r)[1]-C0[1] for r, w_ in zip(rows, want)])   # vi tri lon toc theo chieu sau, doc tren anh nghieng
    for pts, n, bw, lm in G:
        pts = np.array(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; t /= t[-1]; sp = make_interp_spline(t, pts, 3)
        for c_ in range(max(2, round(n/6))):
            tt = np.linspace(0, rn.uniform(max(lm, .62), 1.04), NS); a = rn.uniform(-1, 1); q = sp(np.minimum(tt, 1.02))+np.c_[a*bw*np.sin(np.pi*np.clip(tt*.9+.08, 0, 1))**.8+1.3*np.sin(tt*rn.uniform(4, 8)+rn.uniform(0, 6)), np.zeros(NS)]; px = q*f; dep = cv2.remap(zk.astype(np.float32), px[:, 0].astype(np.float32)[None], px[:, 1].astype(np.float32)[None], 0, borderValue=np.nan)[0]
            y = np.minimum(np.where(np.isnan(dep), 9, dep-.0025), np.where(px[:, 1] < 400, 9, np.interp(px[:, 1], rows, yr))); y = np.where(y > 5, np.interp(np.arange(NS), np.where(y < 5)[0], y[y < 5]), y); y = np.minimum(gaussian_filter1d(y, 1.5, mode='nearest'), np.where(np.isnan(dep), 9, dep-.0018)); y = gaussian_filter1d(y, 1.6, mode='nearest')-rn.uniform(0, .005)*np.sin(np.pi*np.linspace(.05, 1, NS)); y[0] += .006; y[1] += .002
            c = np.array([unproj(PO['front'], a_, b_, w_) for (a_, b_), w_ in zip(px, y)]); tn = un(np.gradient(c, axis=0)); out_ = un(c*[1, 1, 0]-[0, .03, 0]); s1 = un(np.cross(tn, out_)); an = rn.normal()*.35; s1 = s1*np.cos(an)+out_*np.sin(an); w = rn.uniform(.0035, .0058)*(.75+.35*np.sin(np.pi*np.linspace(.1, 1, NS)))
            ac = np.array([-1, -.35, .35, 1.]); ring = c[:, None]+s1[:, None]*(w[:, None]*ac)[..., None]+out_[:, None]*((1-ac**2)*.0012)[None, :, None]; ii = np.arange(NS*4).reshape(NS, 4); A_, B_, C_, D_ = ii[:-1, :-1], ii[:-1, 1:], ii[1:, 1:], ii[1:, :-1]; Ts.append(np.vstack([np.stack([A_, B_, C_], -1).reshape(-1, 3), np.stack([A_, C_, D_], -1).reshape(-1, 3)])+o); Vs.append(ring.reshape(-1, 3)); k = rn.integers(4); fl = rn.choice([-1, 1]); uu = (k+.5+fl*.47*ac)/4; Us.append(np.stack([np.repeat(uu[None], NS, 0), np.repeat((1-np.linspace(.01, .99, NS))[:, None], 4, 1)], -1).reshape(-1, 2)); o += NS*4
    Hh, Wh = 1024, 512; al = np.zeros((Hh*2, Wh*2), np.float32); cl = np.zeros((Hh*2, Wh*2), np.float32)          # anh the toc: 4 kieu, moi kieu chum soi thon dan
    for k in range(4):
        for _ in range(46):
            x0 = rn.normal()*.40; x1 = x0*rn.uniform(.1, .9)+rn.normal()*.12; L1 = rn.uniform(.55, 1); tt = np.linspace(0, L1, 80); xx = (k+.5+.46*np.clip(x0+(x1-x0)*tt**1.5+.05*np.sin(tt*rn.uniform(3, 7)+rn.uniform(0, 6)), -.98, .98))*Wh*2/4; pp = (np.c_[xx, tt*Hh*2]*16).astype(np.int32); b_ = rn.uniform(.6, 1)
            for g in range(79): f_ = np.clip(min(1, (1-tt[g]/L1)*3.5), 0, 1); cv2.line(al, tuple(pp[g]), tuple(pp[g+1]), float(.5+.5*f_), 4 if f_ > .6 else 3 if f_ > .25 else 2, cv2.LINE_AA, 4); cv2.line(cl, tuple(pp[g]), tuple(pp[g+1]), float(b_), 4, cv2.LINE_AA, 4)
    al = cv2.resize(al, (Wh, Hh), interpolation=3)*np.clip(np.linspace(0, 18, Hh), 0, 1)[:, None]; cl = cv2.resize(cl, (Wh, Hh), interpolation=3); im = np.array([19, 18, 23])+((cl**3)*(.75+.5*np.exp(-((np.linspace(0, 1, Hh)-.3)/.16)**2))[:, None])[..., None]*np.array([27, 26, 33]); vv = np.vstack(Vs); tt = np.vstack(Ts); return ('soi', vv, vnorm(vv, tt), tt, np.vstack(Us)[tt], cv2.imencode('.webp', np.dstack([im, al*255]).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 92])[1].tobytes(), 1)
def tran(o, pos, m):
    """xoa vet soi toc in tren da tran"""
    zb_ = zpx(388); w = (s01(zb_, zb_+.005, pos[..., 2])*s01(-.03, -.05, pos[..., 1])*m)[..., None]; c = cv2.morphologyEx(o.astype(np.float32), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (65, 65))); return o*(1-w)+cv2.GaussianBlur(c, (0, 0), 9)*w
def grid_uv(nu, nv, base):
    i = np.arange(nu*nv).reshape(nv, nu); j = np.arange(nu); a, b, c, d = i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]; u0, v0 = np.meshgrid(j/nu, np.arange(nv-1)/(nv-1)); u1 = u0+1/nu; v1 = v0+1/(nv-1); q_ = lambda x, y: np.stack([x, y], -1).reshape(-1, 2); A_, B_, C_, D_ = q_(u0, v0), q_(u1, v0), q_(u1, v1), q_(u0, v1); a, b, c, d = [x.ravel()+base for x in (a, b, c, d)]
    return np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]), np.vstack([np.stack([A_, B_, C_], 1), np.stack([A_, C_, D_], 1)])
def locks():
    """hai lon toc roi truoc ma: tam cong lay hinh tu anh truoc"""
    from look_geo import unproj
    out = []
    for x0, x1 in ((295, 500), (790, 960)):
        nx, ny = 13, 25; g = [(x, y) for y in np.linspace(385, 900, ny) for x in np.linspace(x0, x1, nx)]; mid = 627; pts = np.array([unproj(PO['front'], x, y, -.016+.04*(max(0, abs(x-mid)-190)/150)**1.5) for x, y in g]); uv = np.array([(x/1254, 1-y/1254) for x, y in g]); i = np.arange(nx*ny).reshape(ny, nx); a, b, c, d = [t.ravel() for t in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])]; out.append((pts, uv, np.vstack([np.c_[a, d, c], np.c_[a, c, b]])))
    return out
def morphs():
    """hinh bieu cam FACS cua ICT (53 hinh, tru 4 hinh dao mat ngang gan nhu khong thay), met"""
    return {k: np.vstack([d, np.zeros((len(V)-len(d), 3))]) for k, d in lay_bieu_cam.doc(W+'/bieu_cam.npz').items() if not k.startswith(('eyeLookIn', 'eyeLookOut'))}
def inside():
    """rang, nuou, luoi: mau phang, toi dan vao trong mieng"""
    fs = dict(M_Teeth=[], M_GumsTongue=[]); m = None; o = []
    for l in open(os.environ['ICT']+'/generic_neutral_mesh.obj'):
        if l.startswith('usemtl'): m = l.split()[1]
        elif l.startswith('f ') and m in fs: a = [int(t.split('/')[0])-1 for t in l.split()[1:]]; fs[m].append(a if len(a) == 4 else a+[a[-1]])
    for k, c in (('M_Teeth', (212, 222, 232)), ('M_GumsTongue', (118, 108, 186))):
        F = np.array(fs[k]); t = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); y = X[t][..., 1]; y0 = X[np.unique(t), 1].min(); u = np.clip((y-y0)/.035, .02, .98); w_ = np.clip(np.linspace(0, 1, 64)/.62, 0, 1)[None, :, None]**.8; im = (np.array(c)[None, None]*(1-w_)+np.array([26, 20, 46])*w_).repeat(8, 0).astype(np.uint8); o.append((k[2:], V, Nn, t, np.stack([u, np.full_like(u, .5)], -1), cv2.imencode('.jpg', im, [1, 95])[1].tobytes(), 0))
    return o
def trong_da(pos, m, D, N):
    """1 = diem mang toc nam ngoai da, 0 = chim duoi da (phia truoc): bo di de cau may khong lam soi toc ngam loi ra"""
    p = pos[m]; i = cKDTree(D).query(p, workers=-1)[1]; h = ((p-D[i])*N[i]).sum(1); w = np.ones(m.shape, np.float32); w[m] = np.maximum(s01(-.0006, .0002, h), s01(-.045, -.03, p[:, 1])); return w
def main():
    nX = len(X); ne = 40*24; bs = nX+2*ne; parts = []; tri = lambda F: np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); enc = lambda im, a=None, ql=92: cv2.imencode('.jpg', im, [1, ql])[1].tobytes() if a is None else cv2.imencode('.webp', np.dstack([im, a*255]).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])[1].tobytes()
    bui_ = V[bs+200*140:].mean(0); ee_ = lambda p: (lambda q_: np.hypot((q_[:, 0]-684)/72, (q_[:, 1]-556)/108)+9*(np.abs(p[:, 0]) < .04))(proj(np.c_[np.abs(p[:, 0]), p[:, 1:]], PO['left'])[0])
    T_, U = grid_uv(200, 140, bs); o, al, pos, m = bake(U, T_, 2048, True); ph = np.abs(np.degrees(np.arctan2(pos[..., 0], -(pos[..., 1]-.01)))); o = dark(o, s01(22, 40, ph)*m);  y, z = pos[..., 1], pos[..., 2]; rn = np.random.default_rng(1); rag = sum(np.interp(np.arange(2048), np.linspace(0, 2048, n_), rn.normal(size=n_))*am for n_, am in ((40, .003), (260, .003), (900, .0025)))[None]; ph_ = np.abs(np.degrees(np.arctan2(pos[..., 0], -(y-.01)))); a = s01(.25, .75, al)*(1-s01(22, 40, ph_))+s01(.4, .85, al)*s01(22, 40, ph_); 
    sx = np.abs(pos[..., 0]); Pq, _ = proj(np.stack([sx, y, z], -1).reshape(-1, 3), PO['left']); ex_, ey_ = Pq[:, 0].reshape(sx.shape), Pq[:, 1].reshape(sx.shape); ear = s01(1.25, 1., np.hypot((ex_-684)/72, (ey_-556)/108))*(sx > .04)*m
    line = 640+(ey_-470)*.38; under = np.maximum(s01(line+20, line+50, ex_), s01(505, 490, ey_)); a = a*(1-ear)+under*ear       # duoi vanh tai: co toc o phia tren va phia sau
    fr = s01(.0, -.03, y); a *= s01(-.078, -.066, z)*(1-fr)+fr*s01(-.02, .0, z); a = np.maximum(a, s01(112, 120, ph)*s01(-.015, .005, z)*m); a = np.maximum(a, s01(80, 90, ph)*s01(.03, .045, z)*m)
    n_, lb_, st_, _ = cv2.connectedComponentsWithStats((a > .3).astype(np.uint8)); a *= np.r_[1, st_[1:, 4] > 6000][lb_]; n_, lb_, st_, _ = cv2.connectedComponentsWithStats((a < .3).astype(np.uint8)); a = np.where(np.r_[0, st_[1:, 4] < 3000][lb_] > 0, 1, a); a = cv2.GaussianBlur(mep_toc.mep(a.astype(np.float32), pos, m, C1, bui_).astype(np.float32), (0, 0), .8); a = (a*(1-ear)+np.minimum(a, under)*ear).astype(np.float32); vs_ = np.unique(FV[FM == 0]); a = (a*trong_da(pos, m, V[vs_], Nn[vs_])).astype(np.float32); cv2.imwrite(f'{W}/bk_toc.png', o); cv2.imwrite(f'{W}/bk_toca.png', a*255); o = mep_toc.soi_ve_bui(o, a, pos, m, C1, bui_); cv2.imwrite(f'{W}/bk_toc.png', o); toc_ = ('toc', V, Nn, T_, U, enc(o, a), 1); Dt = pos[::3, ::3][(a*m)[::3, ::3] > .45]
    sk = {}; sk0 = {}
    for nme, bk, S in (('mat', 0, 2048), ('gay', 1, 1024)):
        f = FM == bk; T_, U = tri(FV[f]), VT[tri(FT[f])]-[bk, 0]; o, al, pos, m = bake(U, T_, S, False); sk0[nme] = (tran(o, pos, m) if nme == 'mat' else o, pos, m); uu = U.reshape(-1, 2); px = np.stack([uu[:, 0]*S-.5, (1-uu[:, 1])*S-.5], 1); co = np.full((len(V), 3), np.nan); co[T_.ravel()] = remap(cv2.GaussianBlur(o.astype(np.float32), (0, 0), S/300), px[:, 0], px[:, 1]); sk[nme] = (o, pos, m, T_, U, px, co, S)
    deuda(sk0); FQ = FV[~FM]; vm = np.unique(FQ); vm = vm[(np.abs(X[vm, 0]) < .020) & (X[vm, 1] < -.085) & (np.abs(X[vm, 2]+.002) < .020)]; ao = np.ones(len(V)); ao[vm] = mat_mieng.toi(X, FQ, vm); ha_ = np.linalg.norm(lay_bieu_cam.doc(W+'/bieu_cam.npz')['jawOpen'], axis=1)*1e3; al_ = np.zeros(len(V)); al_[:len(X)] = ha_ > ha_[np.abs(X[:, 2]+.047) < .02].max()*.5; sau_ = mat_mieng.min_luoi(khoi_mat.sau_mui(X, FQ, ao), FQ, 1); ao = mat_mieng.min_luoi(ao, FQ, 6); o, pos, m = sk0['mat']; _, _, _, T_, U, px, _, S = sk['mat']; kin = zbuf(U.reshape(-1, 2)*[S, -S]+[0, S], np.zeros(len(px)), np.arange(len(px)).reshape(-1, 3), ao[T_.ravel()][:, None], S)[1][..., 0]; kin = np.where(m, kin, 1).astype(np.float32); dm = zbuf(U.reshape(-1, 2)*[S, -S]+[0, S], np.zeros(len(px)), np.arange(len(px)).reshape(-1, 3), al_[T_.ravel()][:, None], S)[1][..., 0]; sau_ = zbuf(U.reshape(-1, 2)*[S, -S]+[0, S], np.zeros(len(px)), np.arange(len(px)).reshape(-1, 3), sau_[T_.ravel()][:, None], S)[1][..., 0]
    if CHINH: [sk0.__setitem__(n, (mau_chinh(n, *sk0[n]), *sk0[n][1:])) for n in sk0]
    mep_toc.sau_tai(sk0, ee_)
    o = long_mi.xoa_in(sk0['mat'][0], pos, m, X, FQ, proj, PO['front']); o = mep_toc.vet_moi(o, pos, m, dm, proj, PO['front'], RL, ref['front']); o = mep_toc.khoe_moi(o, pos, m, proj, PO['front'], RL); d_, t_ = khoi_mat.do_ranh(pos); k_ = (np.exp(-((d_-.0003)/np.where(d_ > 0, .0016, .0009))**2)*s01(.12, .5, t_)*s01(1., .85, t_)*(pos[..., 1] < -.075)*m)[..., None]; o = o*(1-k_*np.array([.13, .13, .07])); sk0['mat'] = (mep_toc.lo_mui(o, m, kin, pos, sau_), pos, m)
    for nme in sk: o = sk0[nme][0]; _, pos, m, T_, U, px, _, S = sk[nme]; co = np.full((len(V), 3), np.nan); co[T_.ravel()] = remap(cv2.GaussianBlur(o.astype(np.float32), (0, 0), S/300), px[:, 0], px[:, 1]); sk[nme] = (o, pos, m, T_, U, px, co, S)
    for nme, other, sh in (('mat', 'gay', .7), ('gay', 'mat', .3)):
        o, pos, m, T_, U, px, co, S = sk[nme]; vv = T_.ravel(); df = (sk[other][6]-co)[vv]*sh; j = ~np.isnan(df[:, 0]) & (ee_(V[vv]) > 1.35) & ((V[vv, 1] > -.045) | (V[vv, 2] < -.06)); D0, M0 = np.zeros((S, S, 3), np.float32), np.zeros((S, S), np.float32); 
        for a_, b_ in ((0, 1), (1, 2), (2, 0)):                          # rai deu doc canh chung
            ia, ib = np.arange(len(T_))*3+a_, np.arange(len(T_))*3+b_; e_ = j[ia] & j[ib]; ia, ib = ia[e_], ib[e_]
            for t_ in np.linspace(0, 1, 40): q_ = (px[ia]*(1-t_)+px[ib]*t_).round().astype(int).clip(0, S-1); D0[q_[:, 1], q_[:, 0]] = df[ia]*(1-t_)+df[ib]*t_; M0[q_[:, 1], q_[:, 0]] = 1
        add = 0; wt = 0
        for sg, ww in ((S/340, 1.), (S/110, .02), (S/40, .0006)): add = add+ww*cv2.GaussianBlur(D0, (0, 0), sg)*sg**2; wt = wt+ww*cv2.GaussianBlur(M0, (0, 0), sg)*sg**2
        o = np.clip(o+add/(wt+.0004)[..., None]*s01(0, .004, wt)[..., None], 0, 255)
        k = (s01(.052, .066, pos[..., 1])*s01(-.03, -.012, pos[..., 2]))[..., None]*m[..., None]; o = o*(1-k)+np.array([26, 23, 27])*k; o = mep_toc.toi_da(o, pos, m, Dt, C1, bui_, ee_)
        if nme == 'gay': o = mep_toc.trong_mieng(o, pos, m)
        if nme == 'mat': yo, xo = long_mi.o_trong(m); o = np.asarray(o).copy(); cv2.circle(o, (int(xo), int(yo)), 24, (24, 22, 28), -1); uvm = ((xo+.5)/S, 1-(yo+.5)/S)
        cv2.imwrite(f'{W}/bk_{nme}.png', o); parts.append((nme, V, Nn, T_, U, enc(o), 0))
    bong_ = []
    for e in (0, 1):
        k_ = slice(nX+e*ne, nX+(e+1)*ne); T_, _ = grid_uv(40, 24, 0); bk_ = lambda u, t, S_, h, P_: (lambda cu: (V.__setitem__(k_, P_), bake(u, t+nX+e*ne, S_, h), V.__setitem__(k_, cu))[1])(V[k_].copy()); [bong_.append((n_, v_, nn_, t_, u_, enc(i_, a_), int(a_ is not None))) for n_, v_, nn_, t_, u_, i_, a_ in nhan_cau.tao(X, FQ, V[k_].copy(), T_, Nn[k_], e, (eL, eR)[e], bk_)]
    parts += [q_ for q_ in bong_ if not q_[6]]
    T_, U = grid_uv(48, 28, bs+200*140); o, al, pos, m = bake(U, T_, 1024, True, True); o = dark(o, m*1., 80); parts.append(('bui', V, Nn, T_, U, enc(o), 0))
    im = ref['front'].astype(np.float32); L = cv2.cvtColor(ref['front'], cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32); yy, xx = np.mgrid[0:1254, 0:1254]; face = np.zeros((1254, 1254), np.uint8); cv2.fillConvexPoly(face, cv2.convexHull(RL[:468].astype(np.int32)), 1); a = s01(125, 70, L)*s01(395, 450, yy)*s01(890, 850, yy)*(1-s01(780, 815, yy)*s01(425, 450, xx)*s01(830, 805, xx))*(1-cv2.GaussianBlur(cv2.erode(face, np.ones((65, 65))).astype(np.float32), (0, 0), 6)); c = pull(im, s01(.5, .9, a).astype(np.float32)); tex = enc(dark(c, np.ones((1254, 1254)), 40), a)
    for i, (p, uv, t) in enumerate([]): parts.append((f'lon{i}', p, np.tile([0, -1., 0], (len(p), 1)), t, uv[t], tex, 1))
    parts.insert(4, toc_); parts.append(soi()); parts += inside()+[q_ for q_ in bong_ if q_[6]]; MO = mi_mat.sua(morphs(), X, FQ, eL, eR); vm_, nm_, tm_, um_, dm_ = long_mi.tao(X, FQ, {k: d[:len(X)] for k, d in MO.items()}, uvm); V2, N2 = np.vstack([V, vm_]), np.vstack([Nn, nm_]); MO = {k: np.vstack([d, dm_[k]]) for k, d in MO.items()}; nv = len(V)
    parts = [(p[0], V2, N2, *((np.vstack([p[3], tm_+nv]), np.concatenate([p[4], um_])) if p[0] == 'mat' else p[3:5]), *p[5:]) if len(p[1]) == nv else p for p in parts]; globals()['V'] = V2; glb(parts, sys.argv[1], MO)
def glb(parts, path, MO={}):
    J = dict(asset=dict(version='2.0'), extensionsUsed=['KHR_materials_unlit', 'EXT_texture_webp'], scene=0, scenes=[dict(nodes=list(range(len(parts))))], nodes=[], meshes=[], materials=[], textures=[], images=[], samplers=[dict(wrapT=33071, magFilter=9729, minFilter=9987)], accessors=[], bufferViews=[]); B_ = b''; seen = {}
    def bv(b, tgt=None):
        nonlocal B_; B_ += b'\0'*(-len(B_) % 4); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B_), byteLength=len(b), **({'target': tgt} if tgt else {}))); B_ += b; return len(J['bufferViews'])-1
    for i, (nme, V_, N_, T_, U, img, al) in enumerate(parts):
        key = np.c_[T_.reshape(-1, 1), np.round(U.reshape(-1, 2)*65536)].astype(np.int64); _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); vi = T_.ravel()[fi]; sw = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]].astype('<f4'); P, N, uv = sw(V_[vi]), sw(N_[vi]), U.reshape(-1, 2)[fi].astype('<f4').copy(); uv[:, 1] = 1-uv[:, 1]; ix = inv.reshape(-1).astype('<u4'); a0 = len(J['accessors'])
        J['accessors'] += [dict(bufferView=bv(P.tobytes(), 34962), componentType=5126, count=len(P), type='VEC3', min=P.min(0).tolist(), max=P.max(0).tolist()), dict(bufferView=bv(N.tobytes(), 34962), componentType=5126, count=len(N), type='VEC3'), dict(bufferView=bv(uv.tobytes(), 34962), componentType=5126, count=len(uv), type='VEC2'), dict(bufferView=bv(ix.tobytes(), 34963), componentType=5125, count=len(ix), type='SCALAR')]
        tg = {k_: sw(d_[vi]) for k_, d_ in MO.items()} if len(V_) == len(V) else {}; tg = tg if any(np.abs(t_).max() > 1e-5 for t_ in tg.values()) else {}; at = []
        for t_ in tg.values(): J['accessors'].append(dict(bufferView=bv(t_.tobytes(), 34962), componentType=5126, count=len(t_), type='VEC3', min=t_.min(0).tolist(), max=t_.max(0).tolist())); at.append(dict(POSITION=len(J['accessors'])-1))
        if img not in seen: J['images'].append(dict(bufferView=bv(img), mimeType='image/webp' if al else 'image/jpeg')); k = len(J['images'])-1; J['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=k))) if al else dict(sampler=0, source=k)); seen[img] = len(J['textures'])-1
        J['materials'].append(dict(name=nme, doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=seen[img]), metallicFactor=0), extensions=dict(KHR_materials_unlit={}), **(dict(alphaMode='BLEND') if al else {}))); J['meshes'].append(dict(name=nme, primitives=[dict(attributes=dict(POSITION=a0, NORMAL=a0+1, TEXCOORD_0=a0+2), indices=a0+3, material=i, **(dict(targets=at) if at else {}))], **(dict(weights=[0]*len(at), extras=dict(targetNames=list(tg))) if at else {}))); J['nodes'].append(dict(name=nme, mesh=i)); print(nme, len(P), len(T_))
    J['buffers'] = [dict(byteLength=len(B_))]; j = json.dumps(J).encode(); j += b' '*(-len(j) % 4); B_ += b'\0'*(-len(B_) % 4); open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(j)+len(B_))+struct.pack('<I4s', len(j), b'JSON')+j+struct.pack('<I4s', len(B_), b'BIN\0')+B_); print('GLB MB', round(os.path.getsize(path)/1e6, 2))
if __name__ == '__main__': main()
