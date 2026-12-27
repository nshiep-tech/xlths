"""Render luoi dau+toc o goc bat ky: moi diem lay mau tu cac anh mau co goc gan nhat."""
from grid import *
from skin import VT, FT, FM
def remap(im, x, y, it=1, b=0, bm=cv2.BORDER_CONSTANT):
    n = x.size; w = 1024; h = -(-n//w); f = lambda a: np.pad(np.asarray(a, np.float32).ravel(), (0, h*w-n)).reshape(h, w); o = cv2.remap(im, f(x), f(y), it, borderMode=bm, borderValue=b); return o.reshape(h*w, *o.shape[2:])[:n]
V, T, L_, Nn = build(); isS = L_[T[:, 0]] > .5; TS, TK = T[isS], T[~isS]
def warp(v):
    src, dst = (q['LF'].copy(), RL) if v == 'front' else (q['LQ'], RQ); src[EYEI] = dst[EYEI] if v == 'front' else src[EYEI]; k = [i for i in range(468) if i not in FOREH]; rb = RBFInterpolator(src[k], (dst-src)[k], neighbors=60, smoothing=30, kernel='thin_plate_spline')
    g = np.stack(np.meshgrid(np.linspace(0, SZ, 100), np.linspace(0, SZ, 100)), -1).reshape(-1, 2); r_ = np.min(np.linalg.norm(g[:, None]-src[k][None], axis=2), 1); o = rb(g)*np.exp(-(np.maximum(r_-20, 0)/60)**2)[:, None]; return cv2.resize(o.clip(-25, 25).reshape(100, 100, 2).astype(np.float32), (1254, 1254))
raw = {}
def soft(v):
    """do dam toc 0..1 theo tung diem anh"""
    L = cv2.cvtColor(ref[v], cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32); core = cv2.dilate(hairmask(v), np.ones((25, 25))); a = np.clip((165-L)/75, 0, 1)*core; ex = np.ones_like(a); raw[v] = (a, ex)
    if v == 'left': e = np.zeros_like(L); cv2.ellipse(e, (678, 552), (62, 98), 15, 0, 360, 1, -1); ex *= 1-e
    else:
        lm = RL if v == 'front' else RQ
        for g in (EYEI[:16], EYEI[16:], BROW[0], BROW[1]): t = np.zeros_like(L); cv2.fillConvexPoly(t, cv2.convexHull(lm[g].astype(np.int32)), 1); ex *= 1-cv2.GaussianBlur(cv2.dilate(t, np.ones((41, 41) if len(g) == 16 else (17, 17))), (0, 0), 5)
    return (a*ex).astype(np.float32)
def clean(v):
    im = ref[v].copy(); m = np.zeros(im.shape[:2], np.uint8); cv2.circle(m, dict(quarter=(664, 607), left=(381, 604), front=(776, 596))[v], 7, 1, -1); return cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA).astype(np.float32)
SRC = []
yaw = {v: -Ro.from_rotvec(PO[v][:3]).as_euler('zxy', degrees=True)[0] for v in PO}
for v in PO:
    P, d = proj(V, PO[v]); zk, _ = zbuf(P, d, TK, np.zeros((len(V), 1)), 1254); zs, _ = zbuf(P, d, T, np.zeros((len(V), 1)), 1254); off = warp(v) if v != 'left' else np.zeros((1254, 1254, 2), np.float32)
    im = ref[v].astype(np.float32); fgm = cv2.GaussianBlur(cv2.erode(fg(v), np.ones((9, 9))).astype(np.float32), (0, 0), 1.2); vis = fgm; base = dict(v=v, zk=zk.astype(np.float32), zs=zs.astype(np.float32), off=off, a=soft(v), fg=fgm)
    SRC.append(dict(base, im=im, mir=0, yaw=yaw[v])); 
    if v != 'front': SRC.append(dict(base, im=clean(v), mir=1, yaw=-yaw[v]))
gains = {}
S0 = cv2.resize(cv2.imread(W+'/skin0.png'), (1024, 1024)).astype(np.float32); S1 = cv2.imread(W+'/skin1.png').astype(np.float32); VC = np.full((len(V), 3), 190.); 
for S_, bk in ((S0, 0), (S1, 1)): f = FM == bk; uv = VT[FT[f]].reshape(-1, 2)-[bk, 0]; VC[FV[f].ravel()] = remap(S_, uv[:, 0]*1023, (1-uv[:, 1])*1023)
VC[(V[:, 1] > .022) & (V[:, 2] > -.02)] = (26, 23, 27)   # da dau khuat duoi toc
if os.environ.get('EXC'): SRC = [s for s in SRC if s['v'] != os.environ['EXC']]
def view(deg): p = PO['front'].copy(); p[:3] = Ro.from_euler('z', -deg, degrees=True).as_rotvec(); return p
def shade(p, deg, S=1254):
    P, d = proj(V, p); R = Ro.from_rotvec(p[:3]).as_matrix(); out = None; cam = C0+R.T@np.array([0, -DIST, 0])
    for lay, TT in ((0, TK), (1, TS)):
        zb, G = zbuf(P, d, TT, np.c_[V, Nn, VC], S); m = zb < 1e8; pt, nn, vc = G[m][:, :3], un(G[m][:, 3:6]), G[m][:, 6:]; col = np.zeros((len(pt), 3)); W_ = np.zeros(len(pt)); al = np.zeros(len(pt)); back = np.zeros((len(pt), 3)); bw = np.zeros(len(pt))
        ys = sorted(s['yaw'] for s in SRC); 
        for s in SRC:
            i = ys.index(s['yaw']); lo = ys[i-1] if i else -999; hi = ys[i+1] if i < len(ys)-1 else 999; dd = float(np.clip(deg, ys[0], ys[-1])); w = max(0, (dd-lo)/(s['yaw']-lo) if dd <= s['yaw'] else (hi-dd)/(hi-s['yaw'])); w = w*w*(3-2*w); w = w*w*(3-2*w)
            sg = np.array([-1, 1, 1]) if s['mir'] else 1; Q, dq = proj(pt*sg, PO[s['v']]); Rq = Ro.from_rotvec(PO[s['v']][:3]).as_matrix(); c = (un(C0+Rq.T@np.array([0, -DIST, 0])-pt*sg)*(nn*sg)).sum(1); mx, my = Q[:, 0].astype(np.float32)[None], Q[:, 1].astype(np.float32)[None]; sm_ = lambda A, x=mx, y=my, b=0.: remap(A, x, y, 1, b)
            zz = s['zk'] if lay == 0 else s['zs']; vis = np.clip((sm_(zz, b=1e9)+.008-dq)/.006, 0, 1)*np.clip((c-.05)/.25, 0, 1); inn = (Q > 1).all(1) & (Q < 1252).all(1)
            if lay == 0: o = np.stack([sm_(s['off'][..., k]) for k in (0, 1)], 1).astype(np.float32); mx, my = mx+o[:, 0], my+o[:, 1]; ok = vis*(1-np.clip(sm_(s['a'], mx, my)*1.6, 0, 1))*np.clip((sm_(s['fg'], mx, my)-.5)*2, 0, 1); a_ = None
            else: a_ = sm_(s['a']); ok = vis*np.clip((sm_(s['fg'])-.5)*2, 0, 1)
            c_ = remap(s['im'], mx, my, cv2.INTER_CUBIC, 0, cv2.BORDER_REPLICATE); ok = ok*inn; ww = ok*(w+1e-3*max(0, 1-abs(dd-s['yaw'])/120)); wc = ww if a_ is None else ww*(a_**2+1e-4); col += c_*wc[:, None]; W_ += ww; bw += wc
            if a_ is not None: al += a_*ww
        cv = np.clip(W_/2e-4, 0, 1); col = col*(W_/np.maximum(bw, 1e-12))[:, None]
        if lay == 0: col = col/np.maximum(W_, 1e-9)[:, None]*cv[:, None]+vc*(1-cv[:, None]); out = np.full((S, S, 3), 236.); out[m] = col; zz0 = zb
        else:
            hc = col/np.maximum(W_, 1e-9)[:, None]*cv[:, None]+np.array([24, 21, 24])*(1-cv[:, None]); a = al/np.maximum(W_, 1e-9)*cv+(1-cv)*(pt[:, 1] > .0); a = np.clip((a-.25)/.5, 0, 1); a = a*a*(3-2*a); a *= np.clip((pt[:, 2]+.035)/.015, 0, 1)*(zb[m] < zz0[m]+.02); out[m] = out[m]*(1-a[:, None])+hc*a[:, None]
    return out.clip(0, 255).astype(np.uint8)
if __name__ == '__main__':
    A = []
    for a in sys.argv[2:]:
        t0 = time.time(); p = PO[a] if a in PO else view(float(a)); d = yaw[a] if a in PO else float(a); i = shade(p, d); cv2.imwrite(f"{W}/gr{os.environ.get('EXC', '')}_{a}.png", i); A.append(cv2.resize(i, (480, 480), interpolation=3)); print(a, round(time.time()-t0, 1), flush=True)
    while len(A) % 3: A.append(np.full((480, 480, 3), 255, np.uint8))
    cv2.imwrite(sys.argv[1], np.vstack([np.hstack(A[i:i+3]) for i in range(0, len(A), 3)]))
