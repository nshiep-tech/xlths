"""Lay mau da tu 3 anh mau len UV cua dau: bu lech theo moc, bo vung bi toc che, lam phang bong."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit; from fit import *
from scipy.interpolate import RBFInterpolator
q = np.load(W+'/fit3.npz'); X = q['X']; PO = dict(front=q['pf'], quarter=q['pq'], left=q['pl']); N_ = 2048
def readuv():
    vt, fv, ft, fm, m = [], [], [], [], None
    for l in open(os.environ['ICT']+'/generic_neutral_mesh.obj'):
        if l.startswith('vt '): vt.append([float(t) for t in l.split()[1:3]])
        elif l.startswith('usemtl'): m = l.split()[1]
        elif l.startswith('f ') and m in ('M_Face', 'M_BackHead'):
            a = [t.split('/') for t in l.split()[1:]]; a = a if len(a) == 4 else a+[a[-1]]; fv.append([int(t[0])-1 for t in a]); ft.append([int(t[1])-1 for t in a]); fm.append(m == 'M_BackHead')
    return np.array(vt), np.array(fv), np.array(ft), np.array(fm)
VT, FV, FT, FM = readuv()
def raster(uv, tri, vals, size):
    out = np.full((size, size, vals.shape[-1]), np.nan, np.float32)
    for t, v in zip(uv, vals[tri]):
        x0, y0 = np.floor(t.min(0)-1).astype(int).clip(0); x1, y1 = np.ceil(t.max(0)+1).astype(int).clip(0, size-1)
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1+1), np.arange(y0, y1+1)); a, b, c = t; D_ = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(D_) < 1e-9: continue
        l2 = ((gx-a[0])*(c[1]-a[1])-(c[0]-a[0])*(gy-a[1]))/D_; l3 = ((b[0]-a[0])*(gy-a[1])-(gx-a[0])*(b[1]-a[1]))/D_; l1 = 1-l2-l3; ok = (l1 > -.02) & (l2 > -.02) & (l3 > -.02)
        out[gy[ok], gx[ok]] = l1[ok][:, None]*v[0]+l2[ok][:, None]*v[1]+l3[ok][:, None]*v[2]
    return out
def normals():
    t = np.vstack([FV[:, [0, 1, 2]], FV[:, [0, 2, 3]]]); n = np.cross(X[t[:, 1]]-X[t[:, 0]], X[t[:, 2]]-X[t[:, 0]]); o = np.zeros_like(X)
    for i in range(3): np.add.at(o, t[:, i], n)
    return o/(np.linalg.norm(o, axis=1, keepdims=True)+1e-12)
def hairmask(v):
    im = ref[v]; L = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)[..., 0]; d = (L < 118).astype(np.uint8)
    if v != 'left':
        lm = RL if v == 'front' else RQ
        for g in (EYEI[:16], EYEI[16:], BROW[0], BROW[1]): h_ = cv2.convexHull(lm[g].astype(np.int32)); t = np.zeros_like(d); cv2.fillConvexPoly(t, h_, 1); d[cv2.dilate(t, np.ones((19, 19))) > 0] = 0
    else: cv2.rectangle(d, (225, 395), (420, 760), 0, -1); cv2.ellipse(d, (680, 555), (62, 98), 15, 0, 360, 0, -1)
    n, lab, st, _ = cv2.connectedComponentsWithStats(d); return (lab == 1+st[1:, 4].argmax()).astype(np.uint8)
def main():
    n = normals(); S = N_; res = []; samp = {}
    tri = np.vstack([FV[:, [0, 1, 2]], FV[:, [0, 2, 3]]]); tt = np.vstack([FT[:, [0, 1, 2]], FT[:, [0, 2, 3]]]); tm = np.r_[FM, FM]
    ims = {}
    for v in PO:
        im = ref[v].astype(np.float32); hm = hairmask(v); bg = im[60:200, 10:80].reshape(-1, 3).mean(0); bad = cv2.dilate(hm, np.ones((9, 9))) | (np.linalg.norm(im-bg, axis=2) < 16).astype(np.uint8)
        if v == 'quarter': bad[(im[..., 0] > im[..., 2]+12)] = 1       # vai ao tim
        g_ = ref[v].min(2); bh = cv2.morphologyEx(g_, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))); th = (bh > 9).astype(np.uint8)
        if v != 'left':
            for i_ in (EYEI[:16], EYEI[16:], BROW[0], BROW[1], LIPO, [1, 2, 98, 327, 129, 358, 64, 294]):
                t = np.zeros_like(th); cv2.fillConvexPoly(t, cv2.convexHull((RL if v == 'front' else RQ)[i_].astype(np.int32)), 1); th[cv2.dilate(t, np.ones((41, 41))) > 0] = 0
        else: th[:, :400] = 0; th[455:655, 610:745] = 0
        n_, lb, st_, _ = cv2.connectedComponentsWithStats(th, connectivity=8); th = np.isin(lb, 1+np.where(st_[1:, 4] > 25)[0]).astype(np.uint8)
        bad = cv2.dilate(bad, np.ones((9, 9))) | cv2.dilate(th, np.ones((7, 7)))
        if v != 'left':
            src, dst = (q['LF'], RL) if v == 'front' else (q['LQ'], RQ); k = [i for i in range(468) if i not in FOREH]
            rb = RBFInterpolator(src[k], (dst-src)[k], neighbors=60, smoothing=30, kernel='thin_plate_spline'); g = np.stack(np.meshgrid(np.linspace(0, SZ, 100), np.linspace(0, SZ, 100)), -1).reshape(-1, 2); o = rb(g).reshape(100, 100, 2)
            r_ = np.min(np.linalg.norm(g[:, None]-src[k][None], axis=2), 1).reshape(100, 100); o = (o*np.exp(-(np.maximum(r_-20, 0)/60)**2)[..., None]).clip(-25, 25).astype(np.float32)
        else: o = np.zeros((100, 100, 2), np.float32)
        nm = im.copy().astype(np.uint8); mole = dict(quarter=(664, 607), left=(381, 604), front=(776, 596))[v]; mk = np.zeros(im.shape[:2], np.uint8); cv2.circle(mk, mole, 7, 1, -1); nm = cv2.inpaint(nm, mk, 5, cv2.INPAINT_TELEA).astype(np.float32)
        ims[v] = (im, nm, bad.astype(np.float32), o)
        P, d = proj(X, PO[v]); zb = np.full((314, 314), 1e9, np.float32); pq_ = P[tri]/4; dq_ = d[tri]
        zi = raster(np.zeros((0, 3, 2)), np.zeros((0, 3), int), np.zeros((1, 1)), 4)
        order = np.argsort(-dq_.mean(1))
        for t, z_ in zip(pq_[order], dq_[order]): cv2.fillConvexPoly(zb, np.round(t).astype(np.int32), float(z_.mean()))
        ims[v] += (zb,)
    for back in (0, 1):
        s = S if not back else 1024; sel = tm == back; uv = VT[tt[sel]]; uv = uv-np.floor(uv.reshape(-1, 2).min(0)+1e-6); uv = uv*[s, -s]+[0, s]
        G = raster(uv, tri[sel], np.hstack([X, n]).astype(np.float32), s); hole = np.isnan(G[..., 0]); p = np.nan_to_num(G[..., :3]).reshape(-1, 3).astype(float); nn = np.nan_to_num(G[..., 3:]).reshape(-1, 3); C, Wg = [], []
        for v, base in (('front', 1.), ('quarter', .8), ('left', .6)):
            im, nm, bad, o, zb = ims[v]; R = Ro.from_rotvec(PO[v][:3]).as_matrix()
            for mir in ((0,) if v == 'front' else (0, 1)):
                pm = p*[-1, 1, 1] if mir else p; nmr = nn*[-1, 1, 1] if mir else nn; P, d = proj(pm, PO[v]); cam = C0+R.T@np.array([0, -DIST, 0]); vd = cam-pm; vd /= np.linalg.norm(vd, axis=1, keepdims=True); c = (vd*nmr).sum(1)
                g = (P/SZ*99).astype(np.float32); off = np.stack([cv2.remap(o[..., i], g[:, 0].reshape(s, s), g[:, 1].reshape(s, s), 1).ravel() for i in (0, 1)], 1); Q = (P+off).astype(np.float32); mx, my = Q[:, 0].reshape(s, s), Q[:, 1].reshape(s, s)
                col = cv2.remap(nm if mir else im, mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE); b_ = cv2.remap(bad, mx, my, 1, borderValue=1); zz = zb[np.clip(P[:, 1]/4, 0, 313).astype(int), np.clip(P[:, 0]/4, 0, 313).astype(int)]
                wv = np.clip((c-.15)/.85, 0, 1)**3*base*(d < zz+.012)*(.55 if mir else 1); wv = wv.reshape(s, s)*(b_ < .05); C.append(col); Wg.append(wv)
        res.append((G, hole, C, Wg))
    # can mau giua cac anh theo anh chinh dien
    G, hole, C, Wg = res[0]; gain = [np.ones(3)]
    for i in range(1, 5): m = (Wg[0] > .15) & (Wg[i] > .1); gain.append(np.median(C[0][m]/np.maximum(C[i][m], 1), 0) if m.sum() > 500 else gain[-1])
    print('he so can mau', np.round(gain, 2).tolist())
    for back, (G, hole, C, Wg) in enumerate(res):
        s_ = 1 if back == 0 else .5; Wg = [w_.astype(np.float32)*np.clip(cv2.distanceTransform((np.pad(w_, 1) > 0.002).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1]/(45*s_), 0, 1)**1.5 for w_ in Wg]; tot = sum(Wg); T = sum(c*g*w_[..., None] for c, g, w_ in zip(C, gain, Wg))/np.maximum(tot, 1e-6)[..., None]; ok = tot > .004
        if back == 0:
            s0 = ok & (np.linalg.norm(T-np.median(T[ok], 0), axis=2) < 40); tone = np.median(T[s0], 0)
            m = s0.astype(np.float32); den = cv2.GaussianBlur(m, (0, 0), 70); low = cv2.GaussianBlur(T*m[..., None], (0, 0), 70)/np.maximum(den, 1e-3)[..., None]; low = np.where(den[..., None] > .02, low, tone)
            lum = low.mean(2, keepdims=True)/tone.mean(); T = T/np.clip(lum, .6, 1.3)**.8
        fill = np.where(ok[..., None], T, 0); a = ok.astype(np.float32); acc = np.zeros_like(T); aw = np.zeros(a.shape, np.float32)
        for sg in (4, 12, 40, 120): k = cv2.GaussianBlur(a, (0, 0), sg); c = cv2.GaussianBlur(fill, (0, 0), sg)/np.maximum(k, 1e-6)[..., None]; u = (k > .02) & (aw == 0); acc[u] = c[u]; aw[u] = 1
        acc[aw == 0] = tone; soft = np.clip(tot/.05, 0, 1); T = T*soft[..., None]+acc*(1-soft[..., None]); T = np.where(hole[..., None], cv2.GaussianBlur(np.where(hole[..., None], tone, T), (0, 0), 3), T)
        cv2.imwrite(f'{W}/skin{back}.png', T.clip(0, 255)); print('phu anh', back, round(float((ok & ~hole).sum()/(~hole).sum()), 3))
    np.savez(W+'/scalpinfo.npz', tone=tone); 
if __name__ == '__main__': main()
