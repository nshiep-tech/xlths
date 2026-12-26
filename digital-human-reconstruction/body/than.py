"""Nan than nen theo 3 bong dang (truoc, trai, sau) cua ref/body.png. Don vi: met; x+ = ben trai nhan vat, y- = phia truoc, z len."""
import numpy as np, cv2, os, sys
from scipy.ndimage import gaussian_filter1d as g1
W_ = os.environ['B_WORK']; z_ = np.load(W_+'/nen.npz'); IMG = cv2.imread('t1_face/ref/body.png'); S = .00145; FLOOR = 1190; CX = dict(truoc=250.5, sau=1036.5); X0 = dict(truoc=0, trai=491, sau=823); SX = 668
MK = {k: cv2.imread(f'{W_}/m_{k}.png', 0) > 127 for k in X0}
ROWS = dict(truoc=[0, 300, 352, 468, 497, 555, 652, 868, 1068, 1190, 1254], sau=[0, 300, 361, 479, 497, 550, 661, 872, 1083, 1190, 1254], trai=[0, 300, 344, 472, 499, 552, 655, 872, 1078, 1191, 1254])
z2r = lambda z, v='truoc': np.interp(FLOOR-z/S, ROWS['truoc'], ROWS[v])
r2z = lambda r: (FLOOR-r)*S
names = list(z_['names']); par = z_['par']; ix = names.index; body = z_['body']
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def pose():
    """dua khop xuong ve dung vi tri doc tren anh"""
    H, T = z_['head'].copy(), z_['tail'].copy(); H2, T2 = {}, {}
    J = dict(pelvis=(0, 590, 672), spine_01=(0, 545, 645), spine_02=(0, 500, 640), spine_03=(0, 440, 650), neck_01=(0, 250, 668), head=(0, 142, 655), clavicle=(12, 283, 655), upperarm=(93, 300, 668), lowerarm=(131, 460, 657), hand=(192, 597, 664), thigh=(54, 605, 668), calf=(63, 868, 676), foot=(77, 1125, 686), ball=(80, 1172, 625))
    tl = dict(hand=(208, 640, 664), ball=(82, 1180, 580), head=(0, 2, 655))
    P3 = lambda q, sg: np.array([sg*q[0]*S, (q[2]-SX)*S, r2z(q[1])]); chain = dict(pelvis='spine_01', spine_01='spine_02', spine_02='spine_03', spine_03='neck_01', neck_01='head', clavicle='upperarm', upperarm='lowerarm', lowerarm='hand', thigh='calf', calf='foot', foot='ball')
    A = {}
    for i, n in enumerate(names):
        b = n[:-2] if n[-2:] in ('_l', '_r') else n; sg = -1 if n.endswith('_r') else 1
        if b not in J: continue
        h, t = H[i], T[i]
        if b in chain: k = chain[b]+(n[-2:] if n[-2:] in ('_l', '_r') else ''); t = H[ix(k)]; t2 = P3(J[chain[b]], sg)
        else: t2 = P3(tl[b], sg)
        if b == 'hand': t = H[ix('middle_01'+n[-2:])]
        h2 = P3(J[b], sg); u = t-h; u2 = t2-h2; L, L2 = np.linalg.norm(u), np.linalg.norm(u2); u /= L; u2 /= L2; v = np.cross(u, u2); c = u@u2; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3)+K+K@K/(1+c); la = .86 if b == 'hand' else 1.12; M = R @ (la*np.eye(3)+(np.clip(L2/L, .7, 1.6)-la)*np.outer(u, u)); A[n] = (M, h2-M@h)
    for sd in ('_l', '_r'):                                              # khep ngon tay: huong ngon ve song song ngon giua
        M, t = A['hand'+sd]; P = lambda n: M@H[ix(n+sd)]+t; mid = P('middle_03')-P('middle_01'); mid /= np.linalg.norm(mid)
        sg = 1 if sd == '_l' else -1; dn = lambda *q: (lambda a: a/np.linalg.norm(a))(np.array([sg*q[0], q[1], q[2]]))
        for f, k, tg, e_ in (('index', .95, dn(.42, .20, -.9), 1.36), ('middle', .95, dn(.44, .08, -.9), 1.34), ('ring', .95, dn(.44, -.05, -.9), 1.34), ('pinky', .9, dn(.42, -.20, -.9), 1.3), ('thumb', .9, dn(.27, -.30, -.93), 1.2)):   # huong va do dai ngon doc tren anh truoc + nghieng
            h = P(f+'_01'); u = P(f+'_03')-h; u /= np.linalg.norm(u); v2 = u*(1-k)+tg*k; v2 /= np.linalg.norm(v2); c = np.cross(u, v2); K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]]); R = (np.eye(3)+(e_-1)*np.outer(v2, v2))@(np.eye(3)+K+K@K/(1+u@v2)); A[f+'_01'+sd] = (R@M, h-R@M@H[ix(f+'_01'+sd)])
    A['Root'] = A['pelvis']
    for i, n in enumerate(names):
        if n not in A: A[n] = A[names[par[i]]]
    W = z_['W']/np.maximum(z_['W'].sum(1, keepdims=True), 1e-6); M = np.stack([A[n][0] for n in names]); t = np.stack([A[n][1] for n in names]); f = lambda P, w: np.einsum('vb,bij,vj->vi', w, M, P)+w@t
    e = np.eye(len(names)); return f(z_['B'], W), np.where((np.arange(len(names)) == ix('head'))[:, None], np.array([0, (662-SX)*S, r2z(196)]), f(H, e)), f(T, e), W
def ext(m, r0, r1): return
_g = (np.arange(5)+.5)/5; _u, _v = [q.ravel() for q in np.meshgrid(_g, _g)]; BW = np.stack([(1-_u)*(1-_v), _u*(1-_v), _u*_v, (1-_u)*_v])
def dens(V, sel):
    """rai diem day tren cac mat co ca 4 dinh trong sel, de do mep that cua luoi"""
    F = z_['F'][sel[z_['F']].all(1)]; return np.einsum('fkc,kp->fpc', V[F], BW).reshape(-1, 3)
def arms(W): return W[:, [i for i, n in enumerate(names) if any(k in n for k in ('upperarm', 'lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb'))]].sum(1)
def runs(row): d = np.flatnonzero(np.diff(np.r_[0, row.astype(int), 0])); return d.reshape(-1, 2)
import scipy.sparse as sp
def lapl():
    F = z_['F'][body[z_['F']].all(1)]; e = np.vstack([F[:, [i, (i+1) % 4]] for i in range(4)]); e = e[e[:, 0] != e[:, 1]]; n = len(body); A = sp.coo_matrix((np.ones(2*len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; d = np.maximum(np.asarray(A.sum(1)).ravel(), 1); return sp.diags(1/d)@A
LP = lapl()
def smooth(V, w, n):
    for _ in range(n):
        for l in (.6, -.61 if n > 40 else 0): V = V+(LP@V-V)*(l*w)[:, None] if l else V
    return V
def cloth(V, W):
    """vung mac do: be mat vai cang, khong giu chi tiet co the"""
    a = arms(W); z = V[:, 2]; return body*(1-ss(.1, .5, a))*ss(r2z(1075), r2z(1050), z)*ss(r2z(262), r2z(300), z)
def fitrows(V, W, it=3):
    """nan tung hang: be rong theo anh truoc+sau, be day theo anh nghieng"""
    a = arms(W); tor = body & (a < .5); R = np.arange(230, 1112, 6); zR = r2z(R); half = np.zeros(len(R)); inn = np.zeros(len(R)); yf, yb = np.zeros(len(R)), np.zeros(len(R))
    for i, r in enumerate(R):
        o, n_ = [], []
        for v in ('truoc', 'sau'):
            row = MK[v][int(round(z2r(zR[i], v)))]; c = CX[v]-X0[v]; q = runs(row)
            if r > 655:                                                   # hai chan
                for p in q:
                    m = p.mean()-c
                    if 25 < abs(m) < 125: o.append(max(abs(p-c))); n_.append(min(abs(p-c)))
            else:
                p = [p for p in q if p[0] < c < p[1]]
                if p: o += [c-p[0][0], p[0][1]-c]; n_.append(0)
        half[i] = np.median(o) if o else np.nan; inn[i] = np.median(n_) if n_ else 0
        q = np.flatnonzero(MK['trai'][int(round(z2r(zR[i], 'trai')))]); yf[i], yb[i] = q.min()+491-SX, q.max()+1+491-SX
    j = R < 372; k = ~np.isnan(half) & ~(j & (R > 268)); half = np.where(R < 412, half[R >= 412][0], half); mid = 0   # vai: do tay ao dinh than, noi suy
    k = ~((R > 425) & (R < 512)); yb = np.interp(R, np.r_[R[k], 470, 490], np.r_[yb[k], -3, -4][...]) if 0 else np.where((R > 425) & (R < 512), np.interp(R, [425, 448, 482, 512], [yb[R <= 425][-1], 15, 8, yb[R >= 512][0]]), yb)
    half, inn, yf, yb = (g1(q, 1.6)*S for q in (half, inn, yf, yb))
    for _ in range(it):
        x, y, z = V.T; ax = np.abs(x); dx_, dy_, dz_ = dens(V, tor).T; dx_ = np.abs(dx_); mo, mi, mf, mb = (np.full(len(R), np.nan) for _ in range(4))
        for i in range(len(R)):
            s = np.abs(dz_-zR[i]) < .005; mo[i] = dx_[s].max(); mi[i] = dx_[s].min() if R[i] > 655 else 0; mf[i], mb[i] = dy_[s].min(), dy_[s].max()
        mo, mi, mf, mb = (g1(q, 1.) for q in (mo, mi, mf, mb)); I = lambda q: np.interp(z, zR[::-1], q[::-1])
        w = (1-ss(.2, .8, a))*ss(r2z(1108), r2z(1070), z)*ss(r2z(236), r2z(290), z); sh = ss(r2z(400), r2z(432), z)
        nx = I(inn)+(ax-I(mi))/np.maximum(I(mo)-I(mi), .01)*(I(half)-I(inn)); ny = I(yf)+(y-I(mf))/np.maximum(I(mb)-I(mf), .01)*(I(yb)-I(yf))
        V = np.c_[np.sign(x)*(ax+(nx-ax)*w*sh), y+(ny-y)*w, z]
    return V
def round_front(V, W, p=2.5, k=.9):
    """ao cang phia truoc: mat cat ngang tron deu, vai khong om theo co the"""
    x, y, z = V.T; a = arms(W); D = dens(V, body & (a < .5)); R = np.arange(290, 490, 5); zR = r2z(R); q = np.array([[np.abs(D[s, 0]).max(), D[s, 1].min(), D[s, 1].max()] for s in (np.abs(D[:, 2]-t) < .006 for t in zR)]); q[:, 0] = np.where(R < 412, np.maximum(q[R >= 412][0, 0], .125), q[:, 0]); hw, yf, yb = (np.interp(z, zR[::-1], g1(c, 1.5)[::-1]) for c in q.T); yc = (yf+yb)/2; t = yc-(yc-yf)*(1-np.clip(np.abs(x)/hw, 0, .97)**p)**(1/p)
    w = k*ss(r2z(485), r2z(440), z)*ss(r2z(300), r2z(335), z)*(1-ss(.05, .5, a))*ss(.0, -.02, y-yc)*body; return np.c_[x, y+(t-y)*w, z]
def round_back(V, W, p=2.6, k=.8):
    """mong: mat cat ngang tron day, het nhon; giu ranh giua nhe"""
    x, y, z = V.T; a = arms(W); D = dens(V, body & (a < .5)); R = np.arange(500, 760, 5); zR = r2z(R); q = np.array([[np.abs(D[s, 0]).max(), D[s, 1].min(), D[s, 1].max()] for s in (np.abs(D[:, 2]-t) < .006 for t in zR)]); hw, yf, yb = (np.interp(z, zR[::-1], g1(c, 3)[::-1]) for c in q.T); yc = (yf+yb)/2; ax = np.abs(x)/hw; t = yc+(yb-yc)*(1-np.clip(np.abs(ax-.42)/.60, 0, .97)**p)**(1/p)*(1-.07*np.exp(-(ax/.12)**2))
    w = k*ss(r2z(735), r2z(655), z)*ss(r2z(505), r2z(560), z)*(1-ss(.05, .5, a))*ss(.0, .025, y-yc)*body; return np.c_[x, y+(t-y)*w, z]
def vn(V):
    F = z_['F'][body[z_['F']].all(1)]; n = np.cross(V[F[:, 2]]-V[F[:, 0]], V[F[:, 3]]-V[F[:, 1]]); o = np.stack([np.bincount(F.ravel(), np.repeat(n[:, j], 4), len(V)) for j in range(3)], 1); return o/np.maximum(np.linalg.norm(o, axis=1), 1e-12)[:, None]
def fitarms(V, H, W):
    """canh tay: be ngang vuong goc voi xuong theo anh truoc va sau"""
    a = arms(W)
    for sd, sg in (('_l', 1), ('_r', -1)):
        P = [H[ix(k+sd)][[0, 2]] for k in ('upperarm', 'lowerarm', 'hand')]; L = np.r_[0, np.cumsum([np.linalg.norm(P[1]-P[0]), np.linalg.norm(P[2]-P[1])])]; tt = np.linspace(.02, L[2]+.01, 60); C = np.stack([np.interp(tt, L, [p[k] for p in P]) for k in (0, 1)], 1); C += 0; D = np.gradient(g1(C, 4, axis=0, mode='nearest'), axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; Nn = np.stack([-D[:, 1], D[:, 0]], 1)*sg   # huong ra ngoai
        lo, hi = [], []
        for c, n in zip(C, Nn):
            e = []
            for v, fx in (('truoc', 1), ('sau', -1)):
                u = np.arange(-.075, .075, S/2); q = c+u[:, None]*n; px = CX[v]-X0[v]+fx*q[:, 0]/S; r = z2r(q[:, 1], v); m = MK[v][r.round().astype(int).clip(0, 1253), px.round().astype(int).clip(0, MK[v].shape[1]-1)]; k = [p for p in runs(m) if p[0] <= len(u)//2+8 and p[1] >= len(u)//2-8]
                if k: e.append(u[[k[0][0], min(k[0][1], len(u)-1)]])
            e = np.mean(e, 0) if e else [np.nan]*2; lo.append(e[0]); hi.append(e[1])
        lo, hi = np.array(lo), np.array(hi); ok = lambda q: np.interp(tt, tt[~np.isnan(q)], q[~np.isnan(q)]); lo, hi = ok(lo), ok(hi)
        s = body & (a > .5) & (V[:, 0]*sg > 0); fr = ~s & 0
        for _ in range(3):
            loc = lambda Q: (lambda i: (i, ((Q-C[i])*Nn[i]).sum(1)))(np.concatenate([np.linalg.norm(q[:, None]-C[None], axis=2).argmin(1) for q in np.array_split(Q, max(1, len(Q)//20000))])); i, u = loc(V[:, [0, 2]]); h = [n for n, q in enumerate(names) if q.endswith(sd) and any(k in q for k in ('hand', 'index', 'middle', 'ring', 'pinky', 'thumb'))]; wh = W[:, h].sum(1); di, du = loc(dens(V, s & (wh < .5))[:, [0, 2]]); ml, mh = (np.array([f(du[di == k]) if (di == k).any() else np.nan for k in range(60)]) for f in (np.min, np.max)); ml, mh = g1(ok(ml), 1), g1(ok(mh), 1)
            t0 = tt[i]; wi = ss(.2, .8, a)*(V[:, 0]*sg > 0)*(1-ss(.3, .9, wh)); inn_ = ss(.075, .11, t0)       # gan nach chi nan phia ngoai
            un = np.where(u > 0, u*hi[i]/np.maximum(mh[i], .008), u*(1+(lo[i]/np.minimum(ml[i], -.008)-1)*inn_)); k = (hi-lo)[i]/np.maximum(mh-ml, .015)[i]; yc = np.interp(t0, L, [H[ix(q+sd)][1] for q in ('upperarm', 'lowerarm', 'hand')]); d = (un-u)*wi
            V = V+np.c_[d*Nn[i, 0], (V[:, 1]-yc)*(k-1)*wi*inn_*.8, d*Nn[i, 1]]
    return V
def tris(F): return np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
def paint(V, T, view, col=None):
    """ve kiem tra: khoi xam hoac mau theo dinh"""
    sx = dict(truoc=V[:, 0], sau=-V[:, 0], trai=V[:, 1])[view]/S; cx = dict(truoc=250, sau=250, trai=190)[view]; d = dict(truoc=V[:, 1], sau=-V[:, 1], trai=-V[:, 0])[view]; P = np.c_[sx+cx, FLOOR-V[:, 2]/S]; n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12; o = np.full((1254, 500, 3), 235, np.uint8); L = dict(truoc=[.3, -.85, .4], sau=[-.3, .85, .4], trai=[.85, -.3, .4])[view]; c = np.clip(n@np.array(L), 0, 1)*170+60
    for t in np.argsort(-d[T].mean(1)): cv2.fillConvexPoly(o, (P[T[t]]*16).round().astype(np.int32), (np.repeat(c[t], 3) if col is None else col[T[t]].mean(0)).tolist(), 8, 4)
    return o
if __name__ == '__main__':
    V, H, T_, W = pose(); T = tris(z_['F'][body[z_['F']].all(1)]); V0 = V; V = smooth(V, cloth(V, W), 14); V = smooth(V, cloth(V, W)*ss(r2z(470), r2z(420), V[:, 2])*ss(r2z(300), r2z(335), V[:, 2])*ss(.02, -.03, V[:, 1])*(1-ss(.05, .4, arms(W))), 40); V = fitarms(fitrows(V, W), H, W); V = smooth(V, body*ss(r2z(1100), r2z(1060), V[:, 2])*(1-ss(r2z(250), r2z(225), V[:, 2]))*(1-ss(r2z(585), r2z(600), V[:, 2])*0)*(V[:, 0].__abs__() < .27), 3); V = fitrows(V, W, 2); V = round_front(V, W); V = round_back(V, W); V = smooth(V, cloth(V, W), 4); V = fitrows(V, W, 2); V = V+vn(V)*.0012*(body*ss(r2z(250), r2z(300), V[:, 2]))[:, None]; V = smooth(V, body*np.exp(-((V[:, 2]-r2z(601))/(13*S))**2)*(arms(W) > .5), 10); np.savez_compressed(W_+'/than.npz', V=V, H=H, T=T_, W=W); o = []
    for k in ('truoc', 'trai', 'sau'):
        for v in (V0, V):
            im = paint(v, T, k); m = np.zeros((1254, 500), np.uint8); sh = {'truoc': 250-CX['truoc'], 'sau': 250-(CX['sau']-823), 'trai': 190-(SX-491)}[k]; yy, xx = np.mgrid[0:1254, 0:500].astype(np.float32); rr = z2r(r2z(yy), k).astype(np.float32); m = cv2.remap(MK[k].astype(np.uint8)*255, (xx-sh).astype(np.float32), rr, 1); c, _ = cv2.findContours((m > 127).astype(np.uint8), 0, 1); cv2.drawContours(im, c, -1, (0, 0, 255), 2); o.append(im)
    cv2.imwrite(W_+'/fit.png', cv2.resize(np.hstack(o), None, fx=.66, fy=.66, interpolation=cv2.INTER_AREA))
