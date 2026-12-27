"""Phu mau than, dung giay, noi dau, gan xuong -> viewer_nguoi/nguoi.glb. Chay sau body/than.py."""
import sys, os, json, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, numba as nb
from than import *
d_ = np.load(W_+'/than.npz'); V, H, W = d_['V'], d_['H'], d_['W']; s01 = ss; HS, HT = .97, np.array([0, 1.4765, .013]); CUT = r2z(238)
def gon_tay(V):
    """mat trong bap tay khong duoc day hon mat ngoai (cho nay anh truoc bi than ao dinh vao nen do sai) -> het mang vai o nach"""
    V = V.copy(); aw = arms(W)
    for sd, sg in (('_l', 1), ('_r', -1)):
        a, b = H[ix('upperarm'+sd)], H[ix('lowerarm'+sd)]; d = b-a; L = np.linalg.norm(d); d /= L; o = np.array([sg, 0, 0])-d*(sg*d[0]); o /= np.linalg.norm(o); t = (V-a)@d; u = (V-a)@o; s = (aw > .6) & (V[:, 0]*sg > 0); g = np.linspace(.03, L*1.05, 26); hi = np.array([np.percentile(u[s & (np.abs(t-q) < .012)], 98) for q in g]); lo = np.array([np.percentile(u[s & (np.abs(t-q) < .012)], 2) for q in g]); r = np.interp(t, g, hi)*1.12+.002; l = np.maximum(-np.interp(t, g, lo), 1e-3)
        k = np.where((u < 0) & (V[:, 0]*sg > 0), np.minimum(r/l, 1), 1); w = s01(.25, .75, aw)*s01(.02, .07, t)*s01(L*1.05, L*.8, t); V += (u*(k-1)*w)[:, None]*o; print('bap tay trong/ngoai mm', (-lo[::5]*1e3).round(), (hi[::5]*1e3).round())
    return V
def co_chan(V):
    """tu gau quan xuong: ong co chan elip do tren anh truoc va nghieng, khong con mu ban chan choc ra truoc giay"""
    V = V.copy(); r = z2r(V[:, 2]); k = s01(1050, 1066, r); rr = [1050, 1069, 1085, 1105, 1125, 1160]; hx = np.interp(r, rr, [18.6, 16.6, 16, 16.4, 17.5, 18])*S; cx = np.interp(r, rr, [79, 78.7, 78.5, 78, 77, 76])*S; yf = np.interp(r, rr, [-9, -6, -5, 0, 4, 4])*S; yb = np.interp(r, rr, [41, 40, 38.5, 36, 37, 38])*S; sg = np.sign(V[:, 0]); cy, hy = (yf+yb)/2, (yb-yf)/2; c0 = np.array([np.interp(r, *zip(*[(q, np.median(np.abs(V[(np.abs(r-q) < 6), j]) if j == 0 else V[(np.abs(r-q) < 6), j])) for q in range(1050, 1130, 8)])) for j in (0, 1)]); a = np.arctan2(V[:, 1]-c0[1], np.abs(V[:, 0])-c0[0]); X = sg*(cx+hx*np.cos(a)); Y = cy+hy*np.sin(a); V[:, 0] += (X-V[:, 0])*k; V[:, 1] += (Y-V[:, 1])*k; return V
# ket qua tu nan (tinh_chinh/nan.py): do lech hinh dang chung + vi tri rieng tung anh de chieu mau dung cho
LV = np.zeros((len(V), 9)); NAN_ = os.environ.get('NAN', 'tinh_chinh/nan.npz')
if os.path.exists(NAN_):
    q = np.load(NAN_); i = q['goc']; V = V.copy(); V[i] += q['d']; H = q['H'].astype(float); LV[i] = np.hstack([q['P_'+k]-V[i] for k in ('truoc', 'trai', 'sau')]); print('tu nan: lech max mm', round(np.linalg.norm(q['d'], axis=1).max()*1e3, 1))
V = co_chan(gon_tay(V)); LV *= s01(1068, 1040, z2r(V[:, 2]))[:, None]*s01(240, 285, z2r(V[:, 2]))[:, None]
from ban_tay import dat_lai, nep_ngon
V, H, KH = dat_lai(V, H, W, names, S, SX, CX['truoc'], r2z)
@nb.njit(cache=True)
def raster(P, A, S):
    """P: toa do pixel tung goc tam giac; A: thuoc tinh; -> anh thuoc tinh + mat na"""
    o = np.zeros((S, S, A.shape[2]), np.float32); m = np.zeros((S, S), np.uint8)
    for t in range(len(P)):
        a, b, c = P[t]; den = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den) < 1e-9: continue
        for y in range(max(0, int(P[t, :, 1].min())-1), min(S-1, int(P[t, :, 1].max())+2)+1):
            for x in range(max(0, int(P[t, :, 0].min())-1), min(S-1, int(P[t, :, 0].max())+2)+1):
                u = ((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den; v = ((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den; w = 1-u-v; e = min(u, v, w)
                if e > -.001 or (e > -.35 and m[y, x] == 0):
                    if m[y, x] == 2: continue
                    o[y, x] = u*A[t, 0]+v*A[t, 1]+w*A[t, 2]; m[y, x] = 2 if e > -.001 else 1
    return o, m
def pull(im, m):
    """lap nen bang mau ben trong nguoi"""
    P = [(im*m[..., None], m)]
    while min(P[-1][1].shape) > 4: a, b = P[-1]; P.append((cv2.pyrDown(a), cv2.pyrDown(b)))
    c = P[-1][0]/np.maximum(P[-1][1], 1e-4)[..., None]
    for a, b in P[-2::-1]: c = cv2.pyrUp(c, dstsize=(a.shape[1], a.shape[0])); k = np.clip(b*4, 0, 1)[..., None]; c = c*(1-k)+a/np.maximum(b, 1e-4)[..., None]*k
    return c
LB = cv2.cvtColor(cv2.GaussianBlur(IMG, (0, 0), 1), cv2.COLOR_BGR2LAB).astype(np.float32)   # phan lop: 0 da, 1 ao tim, 2 quan xam
yy_ = np.mgrid[0:1254, 0:1254][0]; _c = (LB[..., 2] < 122) & (LB[..., 1] > 129); CLS = np.where(_c & (yy_ < 488), 1, np.where((LB[..., 0] < 160) & (yy_ >= 488) & (yy_ < 1090) & (LB[..., 2] < 130), 2, 0)); CLS[(yy_ > 1066) & (CLS == 0) & ((LB[..., 2] < 131) | (LB[..., 1] < 130.5))] = 3; SRC = {}; PRB = {}
for k in X0:
    q = slice(X0[k], X0[k]+MK[k].shape[1]); im = IMG[:, q].astype(np.float32); f = cv2.erode(MK[k].astype(np.uint8), np.ones((5, 5))); M_ = [cv2.morphologyEx(((CLS[:, q] == c) & (f > 0)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5))) for c in range(3)]
    SRC[k] = [pull(im, cv2.erode(a, np.ones((3, 3))).astype(np.float32)) for a in M_]; PRB[k] = pull(np.stack(M_, -1).astype(np.float32), (f > 0).astype(np.float32))
def samp(k, p):
    """tra ve xac suat 3 lop va mau tung lop"""
    x = dict(truoc=CX['truoc']+p[..., 0]/S, sau=CX['sau']-823-p[..., 0]/S, trai=SX-491+p[..., 1]/S)[k]; g = lambda I, it=cv2.INTER_CUBIC: cv2.remap(I, x.astype(np.float32), z2r(p[..., 2], k).astype(np.float32), it, borderMode=1); return g(PRB[k], 1), np.stack([g(I) for I in SRC[k]], 2)
def subdiv(V, F, UV, W):
    """chia moi mat 4, lam tron Catmull-Clark"""
    n = len(V); fp = V[F].mean(1); e = np.sort(np.stack([F, np.roll(F, -1, 1)], -1).reshape(-1, 2), 1); E, inv = np.unique(e[:, 0]*n+e[:, 1], return_inverse=True); E = np.stack([E//n, E % n], 1); inv = inv.reshape(-1, 4); fi = np.repeat(np.arange(len(F)), 4); k = len(E); cnt = np.bincount(inv.ravel(), minlength=k); fs = np.stack([np.bincount(inv.ravel(), fp[fi, j], k) for j in range(3)], 1); mid = V[E].mean(1); ep = np.where((cnt == 2)[:, None], (V[E].sum(1)+fs)/4, mid)
    val = np.bincount(F.ravel(), minlength=n); Q = np.stack([np.bincount(F.ravel(), np.repeat(fp[:, j], 4), n) for j in range(3)], 1)/np.maximum(val, 1)[:, None]; ne = np.bincount(E.ravel(), minlength=n); R = np.stack([np.bincount(E.ravel(), np.repeat(mid[:, j], 2), n) for j in range(3)], 1)/np.maximum(ne, 1)[:, None]; bd = np.zeros(n, bool); bd[E[cnt != 2].ravel()] = True; vp = np.where((bd | (val < 3))[:, None], V, (Q+2*R+(val-3)[:, None]*V)/np.maximum(val, 1)[:, None])
    c, a, b = n+k+np.arange(len(F)), n+inv, n+np.roll(inv, 1, 1); F2 = np.stack([F, a, np.repeat(c[:, None], 4, 1), b], -1).reshape(-1, 4); um = (UV+np.roll(UV, -1, 1))/2; uc = np.repeat(UV.mean(1, keepdims=True), 4, 1); U2 = np.stack([UV, um, uc, np.roll(um, 1, 1)], 2).reshape(-1, 4, 2)
    return np.vstack([vp, ep, fp]), F2, U2, np.vstack([W, W[E].mean(1), W[F].mean(1)])
def normals(V, T): n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); o = np.stack([np.bincount(T.ravel(), np.repeat(n[:, j], 3), len(V)) for j in range(3)], 1); return o/np.maximum(np.linalg.norm(o, axis=1), 1e-12)[:, None]
# ---- dau da co
def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20+n]), bytearray(b[28+n:])
J, B_ = load('viewer_dau/dau.glb')
if 'skins' in J: J.pop('skins'); J['nodes'] = [{k: v for k, v in x.items() if k != 'skin'} for x in J['nodes'] if 'mesh' in x]; J['scenes'][0]['nodes'] = list(range(len(J['nodes'])))      # bo xuong toc, co cua tep dau; xuong_toc.py gan lai sau
def acc(i):
    a = J['accessors'][i]
    if 'sparse' in a or 'bufferView' not in a:             # hinh bieu cam ghi thua: chi cac dinh co dich chuyen
        o = np.zeros((a['count'], 3), '<f4'); s = a.get('sparse')
        if s: g = lambda k, t, n: np.frombuffer(B_, t, n, J['bufferViews'][s[k]['bufferView']]['byteOffset']); o[g('indices', '<u2', s['count'])] = g('values', '<f4', s['count']*3).reshape(-1, 3)
        return o
    v = J['bufferViews'][a['bufferView']]; return np.frombuffer(B_, {5126: '<f4', 5125: '<u4'}[a['componentType']], a['count']*{'VEC3': 3, 'VEC2': 2, 'SCALAR': 1}[a['type']], v['byteOffset']).reshape(a['count'], -1).copy()
def bv(b, tgt=None): B_.extend(b'\0'*(-len(B_) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B_), byteLength=len(b), **({'target': tgt} if tgt else {}))); B_.extend(b); return len(J['bufferViews'])-1
def add(a, typ, ct, tgt=34962, mm=False): a = np.ascontiguousarray(a); J['accessors'].append(dict(bufferView=bv(a.tobytes(), tgt), componentType=ct, count=len(a), type=typ, **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if mm else {}))); return len(J['accessors'])-1
up = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]].astype('<f4')
def skin(W):
    o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w /= w.sum(1, keepdims=True); return dict(JOINTS_0=add(o.astype('<u2'), 'VEC4', 5123), WEIGHTS_0=add(w.astype('<f4'), 'VEC4', 5126))
def whead(z):
    w = np.zeros((len(z), len(names))); k = s01(CUT-.005, CUT+.05, z); w[:, ix('head')] = k; w[:, ix('neck_01')] = 1-k; return w
heads = {}
# ---- sac da dau: keo ve da mat trong anh toan than (nhan he so tung kenh, giu net trang diem)
GAIN = np.array([1.075, 1.085, 1.025])                      # B, G, R do bang kiem.py: anh / mo hinh tren tran, ma, co
for me in J['meshes']:
    if me['name'] not in ('mat', 'gay'): continue
    I_ = J['images'][J['textures'][J['materials'][me['primitives'][0]['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]
    if I_.get('_x'): continue
    v = J['bufferViews'][I_['bufferView']]; im = cv2.imdecode(np.frombuffer(bytes(B_[v['byteOffset']:v['byteOffset']+v['byteLength']]), np.uint8), 1).astype(np.float32); x = im*GAIN; x = np.where(x > 235, 235+(x-235)*.5, x).clip(0, 255).astype(np.uint8); png = 'png' in I_['mimeType']; I_['bufferView'] = bv(cv2.imencode('.png' if png else '.jpg', x, [] if png else [cv2.IMWRITE_JPEG_QUALITY, 93])[1].tobytes()); I_['_x'] = 1
for I_ in J['images']: I_.pop('_x', None)
def gay(P):
    """gay trong anh nghieng o sat hon: keo nua sau co ve bien do tren anh, tat dan truoc chan toc"""
    r = z2r(P[:, 1]); y = -P[:, 2]; k = s01(203, 226, r)*s01(-.03, .012, y)*(np.hypot(P[:, 0], y) < .1); yb = (np.interp(z2r(P[:, 1], 'trai'), [203, 228, 236, 244], [190, 191, 192, 194])+491-SX)*S; q = np.minimum(yb/YB, 1); P = P.copy(); P[:, 2] = -(y+(np.maximum(y, 0)*(q-1))*k); return P
YB = max(float(np.percentile(-(acc(m['primitives'][0]['attributes']['POSITION'])*HS+HT)[:, 2][np.abs((acc(m['primitives'][0]['attributes']['POSITION'])*HS+HT)[:, 1]-CUT) < .006], 98)) for m in J['meshes'] if m['name'] in ('mat', 'gay')); print('gay sau, m', round(YB, 4))
for m in J['meshes']:
    p = m['primitives'][0]; at = p['attributes']; P = acc(at['POSITION'])*HS+HT; P = (gay(P) if m['name'] in ('mat', 'gay') else P).astype('<f4')
    if m['name'] in ('mat', 'gay'):
        I = acc(p['indices']).reshape(-1, 3); I = I[(P[I][..., 1] > CUT-.004).all(1)]; p['indices'] = add(I.reshape(-1, 1), 'SCALAR', 5125, 34963); heads[m['name']] = (P, I, acc(at['TEXCOORD_0']), m)
    at['POSITION'] = add(P, 'VEC3', 5126, mm=True); at.update(skin(whead(P[:, 1])))
    for t in p.get('targets', []): t['POSITION'] = add((acc(t['POSITION'])*HS).astype('<f4'), 'VEC3', 5126, mm=True)
# ---- co than khop co dau
F = z_['F'][body[z_['F']].all(1)]; UV = z_['UV'][body[z_['F']].all(1)]; k = (V[F][..., 2] > r2z(1146)).all(1) & (V[F][..., 2] < CUT+.018).all(1); F, UV = F[k], UV[k]
def ring(P, zc, pc=90): s = (np.abs(P[:, 2]-zc) < .005) & (np.abs(P[:, 0]) < .075); q = P[s]; a = np.arctan2(q[:, 0], -(q[:, 1]+.008)); r = np.hypot(q[:, 0], q[:, 1]+.008); g = np.linspace(-np.pi, np.pi, 49); return np.array([np.percentile(r[np.abs((a-t+np.pi) % (2*np.pi)-np.pi) < .2], pc) if (np.abs((a-t+np.pi) % (2*np.pi)-np.pi) < .2).any() else np.nan for t in g]), g
hp = np.vstack([np.c_[P[:, 0], -P[:, 2], P[:, 1]][np.unique(I)] for P, I, *_ in heads.values()]); tr = lambda P, T: P[T].mean(1); rh, g = ring(np.vstack([hp, *(np.einsum('tkc,k->tc', np.c_[P[:, 0], -P[:, 2], P[:, 1]][I], b) for P, I, *_ in heads.values() for b in ([.6, .2, .2], [.2, .6, .2], [.2, .2, .6]))]), CUT+.006)
use = np.zeros(len(V), bool); use[F.ravel()] = True; rb, _ = ring(dens(V, body), CUT+.004, 50); fill = lambda r: np.interp(g, g[~np.isnan(r)], r[~np.isnan(r)]); rh, rb = fill(rh), fill(rb); print('co dau/than mm', (rh[::8]*1e3).round(1), (rb[::8]*1e3).round(1))
a = np.arctan2(V[:, 0], -(V[:, 1]+.008)); kz = s01(r2z(292), CUT, V[:, 2])*(np.hypot(V[:, 0], V[:, 1]) < .13); q = 1+(np.interp(a, g, (rh-.0012)/rb)-1)*kz; V = V.copy(); V[:, 0] *= q; V[:, 1] = (V[:, 1]+.008)*q-.008
k = s01(r2z(275), CUT, V[:, 2])[:, None]*(np.hypot(V[:, 0], V[:, 1]) < .13)[:, None]; W = W*(1-k)+whead(V[:, 2])*k
V, F, UV, W = subdiv(V, F, UV, np.hstack([W, LV])); W, LV = W[:, :-9], W[:, -9:]; T = tris(F); U = np.concatenate([UV[:, [0, 1, 2]], UV[:, [0, 2, 3]]]); N = normals(V, T); hw = W[:, [i for i, n in enumerate(names) if any(k in n for k in ('hand', 'index', 'middle', 'ring', 'pinky', 'thumb'))]].sum(1); aw = arms(W); fw = W[:, [i for i, n in enumerate(names) if any(k in n for k in ('_02_', '_03_'))]].sum(1)
u0, u1 = U.reshape(-1, 2).min(0), U.reshape(-1, 2).max(0); TS = 2048; U0 = U.copy(); U = (U-u0)/(u1-u0)*.99+.005
def ao(V, N, T, sel, n=72, dist=.05):
    from mathutils.bvhtree import BVHTree
    b = BVHTree.FromPolygons(V.tolist(), T.tolist()); o = np.ones(len(V)); g = (np.arange(n)+.5)/n; ph = np.pi*(1+5**.5)*np.arange(n); D = np.stack([np.sqrt(1-g*g)*np.cos(ph), np.sqrt(1-g*g)*np.sin(ph), g], 1)
    for i in np.flatnonzero(sel):
        z = N[i]; x = np.cross(z, [.3, .9, .2]); x /= np.linalg.norm(x)+1e-9; y = np.cross(z, x); p = V[i]+z*4e-4; o[i] = 1-np.mean([(lambda h: 0 if h[3] is None else 1-h[3]/dist)(b.ray_cast(p.tolist(), q.tolist(), dist)) for q in D@np.stack([x, y, z])])
    return o
import bpy
AO = ao(V, N, T, hw > .1); AO = np.clip((AO-.25)/.6, 0, 1); nm = cv2.GaussianBlur(cv2.imread(os.environ['MPFB_SRC']+'/data/textures/mpfb_fingernails.jpg', 0), (0, 0), 1.2).astype(np.float32)/255; NL = np.zeros(len(V)); uv_ = U0.reshape(-1, 2); NL[T.ravel()] = np.maximum(NL[T.ravel()], nm[((1-uv_[:, 1])*2048).astype(int).clip(0, 2047), (uv_[:, 0]*2048).astype(int).clip(0, 2047)]); NL *= hw > .5; print('AO tay', np.percentile(AO[hw > .5], [5, 50, 95]).round(2), 'mong tay', int((NL > .5).sum()))
def mep_vai(k3, r, p, than):
    """gau ao va cap quan: thay ranh rang cua theo diem anh bang duong cong muot quanh eo; tra ve ranh (hang anh) tai tung diem"""
    an = np.arctan2(p[..., 0], -p[..., 1]); g = np.linspace(-np.pi, np.pi, 121)[:-1]; A = np.concatenate([[np.ones(120)], *[[np.cos(i*g), np.sin(i*g)] for i in range(1, 6)]]).T; o = []
    for c, a, b, du in ((1, 380, 488, -1), (2, 470, 540, 1)):
        q = than & (r > a) & (r < b); ad, kd, rd = an[q], k3[..., c][q], r[q]; y = np.full(120, np.nan)
        for i, t in enumerate(g):
            e = np.abs((ad-t+np.pi) % (2*np.pi)-np.pi) < .06; e &= kd > .5; y[i] = np.percentile(rd[e], 97 if c == 1 else 3)-du*(1.6 if c == 1 else .4) if e.sum() > 20 else np.nan
        ok = ~np.isnan(y); h = np.linalg.lstsq(A[ok], y[ok], rcond=None)[0]; d = np.abs(A@h-y); ok &= d < 3*np.nanmedian(d)+.6; h = np.linalg.lstsq(A[ok], y[ok], rcond=None)[0]; rb = h[0]+sum(h[2*i-1]*np.cos(i*an)+h[2*i]*np.sin(i*an) for i in range(1, 6)); o.append(rb); w = (than & (np.abs(r-rb) < 9)).astype(float)
        v = s01(-.6, .6, (r-rb)*du); e = np.zeros_like(k3); e[..., c] = v; e[..., 0] = 1-v; k3 = k3*(1-w[..., None])+e*w[..., None]; print('ranh', 'gau ao' if c == 1 else 'cap quan', 'hang anh', round(h[0], 1), 'lech rang cua tb px', round(float(np.nanmean(d)), 2), int(ok.sum()), y[::15].round(0))
    return k3, *o
def bake():
    A = np.concatenate([V, N, hw[:, None], aw[:, None], fw[:, None], AO[:, None], NL[:, None], LV], 1).astype(np.float32); o, m = raster(np.stack([U[..., 0]*TS-.5, (1-U[..., 1])*TS-.5], -1), A[T], TS); p, n = o[..., :3], o[..., 3:6]; n = n/np.maximum(np.linalg.norm(n, axis=2), 1e-6)[..., None]; r = z2r(p[..., 2])
    (pf, f), (pb, b) = samp('truoc', p+o[..., 11:14]), samp('sau', p+o[..., 17:20]); wd_ = .38; wf = s01(wd_, -wd_, n[..., 1])[..., None]; ps, sd = samp('trai', p+o[..., 14:17]); leg = ((o[..., 7] < .2)*s01(715, 790, r)*s01(.7, .95, n[..., 0]*np.sign(p[..., 0])))[..., None]
    wp = s01(.45, -.45, n[..., 1])[..., None]; pr = cv2.GaussianBlur((pf*wp+pb*(1-wp))*(m > 0)[..., None], (0, 0), 2.); pr = pr*(1-leg)+ps*leg; pr[..., 1] *= (r < 488); pr[..., 2] *= (r > 484); hi = pr.max(2, keepdims=True); k3 = np.clip((pr-hi)*9+1, 0, 1); k3 /= np.maximum(k3.sum(2, keepdims=True), 1e-6)
    te = np.minimum(*[((p-H[ix('upperarm'+q)])@(lambda d: d/np.linalg.norm(d))(H[ix('lowerarm'+q)]-H[ix('upperarm'+q)]))+(p[..., 0]*g < 0)*9 for q, g in (('_l', 1), ('_r', -1))]); ep = lambda k, w: k3*(1-w[..., None])+np.eye(3)[k]*w[..., None]; k3 = ep(0, s01(.45, .7, o[..., 7])*(te > .092)); k3 = ep(1, s01(.45, .7, o[..., 7])*(te < .078)*(np.abs(n[..., 0]) < 2)*(r < 470)*(n[..., 0]*np.sign(p[..., 0]) < .2)); k3 = ep(2, 1.*((r > 1050) & (r < 1067.5))); k3 = ep(0, 1.*(r >= 1067.5))
    than = (m > 0) & (o[..., 7] < .2) & (np.abs(p[..., 0]) < .2); k3, ra, rq = mep_vai(k3, r, p, than)
    # can tong tung lop giua truoc va sau de het vet noi hai ben
    for c_ in range(3):
        q = (k3[..., c_] > .8) & (np.abs(n[..., 1]) < .3) & (m > 0) & (o[..., 6] < .2)
        if q.sum() > 500: g = np.median(f[..., c_, :][q], 0)-np.median(b[..., c_, :][q], 0); f[..., c_, :] -= g*.5*s01(.8, .1, np.abs(n[..., 1]))[..., None]; b[..., c_, :] += g*.5*s01(.8, .1, np.abs(n[..., 1]))[..., None]
    c = f*wf[..., None]+b*(1-wf[..., None]); c = c*(1-leg[..., None])+sd*leg[..., None]; da = c[..., 0, :]; w = (than & (r > ra+13) & (r < rq-4)).astype(np.float32); lo = cv2.GaussianBlur(da*w[..., None], (0, 0), 14)/np.maximum(cv2.GaussianBlur(w, (0, 0), 14), 1e-3)[..., None]; q = (than*np.maximum(s01(16, 12, r-ra)*(r > ra-3)*(r < rq), s01(-6, -3, r-rq)*(r < rq+2)*s01(.0, .06, np.abs(p[..., 0])+(p[..., 1] > 0)))*(cv2.GaussianBlur(w, (0, 0), 14) > .02))[..., None]
    c[..., 0, :] = (da*(1-q)+lo*q)*(1-.16*than*s01(4.5, 0, r-ra)*(r > ra-3)*(r < rq))[..., None]; c = (c*k3[..., None]).sum(2)   # da sat gau ao: bo vach nau dut doan, giu bong do mem
    # ban tay: mau da canh tay + che khuat moi truong (AO) + do bong phap tuyen + mong tay
    fa = (o[..., 6] < .3) & (o[..., 7] > .8) & (r > 520) & (m > 0); sk = np.median(c[fa], 0) if fa.any() else np.array([192, 203, 233.]); lit = np.clip((n*np.stack([np.sign(p[..., 0]), *[np.ones_like(r)]*2], -1))@np.array([.55, -.45, .55]), -1, 1); ao_ = o[..., 9]; sh = (.86+.17*ao_)*(.965+.085*np.maximum(lit, -.35)); red = np.clip(.25*o[..., 8]+.42*(1-ao_), 0, 1)[..., None]; hc = sk*sh[..., None]*(1-red*np.array([.21, .17, .0])); nep, hong = nep_ngon(p, n, KH, S); hc = hc*(1-hong[..., None]*np.array([.055, .045, .0]))*(1-nep[..., None]*np.array([.10, .095, .06])); nl = o[..., 10:11]; vien = (4*nl*(1-nl))**2; hc = hc*(1-nl)+(sk*np.array([1.03, .985, 1.02])*(1.0+.07*lit[..., None]))*nl; hc = hc*(1-.10*vien*np.array([1.3, 1.2, .7])); kt = (s01(.15, -.35, n[..., 0]*np.sign(p[..., 0]))*s01(.5, .8, o[..., 7])*(te > .09)*s01(640, 540, r))[..., None]; c = c*(1-kt)+sk*(.95+.04*lit[..., None])*kt; k = s01(.25, .75, o[..., 6])[..., None]; c = c*(1-k)+hc*k
    return c, p, n, r, m
tex, pos, nn, row, m = bake()
def tone():
    """mau co cua dau tai mat cat, theo goc quanh co"""
    o = []
    for P, I, uv, me in heads.values():
        v = J['bufferViews'][J['images'][J['textures'][J['materials'][me['primitives'][0]['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['bufferView']]; im = cv2.GaussianBlur(cv2.imdecode(np.frombuffer(bytes(B_[v['byteOffset']:v['byteOffset']+v['byteLength']]), np.uint8), 1), (0, 0), 4); i = np.unique(I); i = i[P[i, 1] < CUT+.012]; h, w = im.shape[:2]; o.append(np.c_[P[i, 0], P[i, 2], im[(uv[i, 1] % 1*h).astype(int).clip(0, h-1), (uv[i, 0] % 1*w).astype(int).clip(0, w-1)]])
    return np.vstack(o)
q = tone(); qa = np.arctan2(q[:, 0], q[:, 1]-.008); an = np.arctan2(pos[..., 0], -(pos[..., 1]+.008)); hc = np.stack([np.interp(an, g, cv2.GaussianBlur(np.array([np.median(q[np.abs((qa-t+np.pi) % (2*np.pi)-np.pi) < .35, 2+j]) for t in g], np.float32)[None], (0, 0), 2, borderType=cv2.BORDER_REPLICATE)[0]) for j in range(3)], -1)
bc = np.stack([np.interp(an, g, [np.median(tex[(m > 0) & (np.abs(pos[..., 2]-CUT) < .006) & (np.abs((an-t+np.pi) % (2*np.pi)-np.pi) < .35)][:, j]) for t in g]) for j in range(3)], -1); print('mau co dau', hc[m > 0].mean(0).round(), 'than', bc[m > 0].mean(0).round())
sk = s01(6, 26, tex[..., 2]-tex[..., 0]); k = (s01(r2z(330), r2z(243), pos[..., 2])*(np.hypot(pos[..., 0], pos[..., 1]) < .16)*sk)[..., None]; tex = tex+(hc-bc)*k
tex = np.where((m > 0)[..., None], tex, pull(tex.astype(np.float32), (m > 0).astype(np.float32))).clip(0, 255).astype(np.uint8); cv2.imwrite(W_+'/tex.png', tex)
# ---- giay: tiet dien theo chieu dai ban chan
def shoe():
    t = np.array([(562, 1168), (568, 1160), (590, 1153), (603, 1149), (625, 1128), (643, 1110), (655, 1094), (663, 1098), (670, 1117), (690, 1131), (700, 1125), (707, 1117), (714, 1114), (719, 1121), (723, 1142), (728, 1160), (731, 1174)]); b = np.array([(562, 1172), (568, 1181), (582, 1188), (610, 1192), (650, 1192), (700, 1190.5), (722, 1187), (731, 1178)]); w = np.array([(562, 9), (566, 19), (575, 27), (595, 33), (620, 33), (650, 29), (680, 27), (705, 27), (722, 22), (731, 11)]); sl = np.array([(562, 1171), (570, 1175), (600, 1178), (640, 1174), (680, 1164), (722, 1156), (731, 1175)])
    nu, nv = 64, 40; u = 562+169*(1-np.cos(np.linspace(0, np.pi, nu)))/2; f = lambda a: np.interp(u, a[:, 0], a[:, 1]); top, bot, wd, so = f(t), f(b), f(w), np.minimum(f(sl), f(b)-1); so = np.maximum(so, top+.5); P = np.zeros((nu, nv, 3)); th = np.linspace(0, 1, nv)
    p_ = np.interp(u, [562, 600, 640, 668, 680, 710, 731], [2.3, 2.2, 1.7, 1.8, 3.5, 3.2, 2.3])
    for i in range(nu):                                                   # v: tu giua de, ra thanh ngoai, len dinh, xuong thanh trong
        a = np.array([0, .8, .97, 1, 1]); hb = np.array([bot[i], bot[i], bot[i]-1.5, bot[i]-4, so[i]]); an = np.linspace(0, np.pi/2, 14)[1:]; x = np.r_[a, np.cos(an)**(2/p_[i])]*wd[i]; r = np.r_[hb, so[i]-(so[i]-top[i])*np.sin(an)**(2/p_[i])]; x, r = np.r_[x, -x[-2:0:-1]], np.r_[r, r[-2:0:-1]]; s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(r)))]; s /= s[-1]; P[i, :, 0] = np.interp(th, s, x); P[i, :, 2] = np.interp(th, s, r); P[i, :, 1] = u[i]
    pr = P.copy(); xc = np.interp(P[..., 1], [570, 722], [87, 66]); Q = np.stack([(P[..., 0]+xc)*S, (P[..., 1]-SX)*S, (1192-P[..., 2])*S], -1); k = np.arange(nu*nv).reshape(nu, nv); F = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); g_ = np.stack(np.meshgrid(np.linspace(.004, .996, nv), np.linspace(.004, .996, nu)), -1).reshape(-1, 2); return Q.reshape(-1, 3), F, g_, pr.reshape(-1, 3)
SV, SF, SU, SP = shoe(); ST = tris(SF); SN = normals(SV, ST); SN = SN if (SN*(SV-SV.mean(0))).sum() > 0 else -SN; UT = 1024
o, sm = raster(np.stack([SU[ST][..., 0]*UT-.5, (1-SU[ST][..., 1])*UT-.5], -1), np.concatenate([SV, SN, SP], 1).astype(np.float32)[ST], UT); p, n, pr = o[..., :3], o[..., 3:6], o[..., 6:]; n = n/np.maximum(np.linalg.norm(n, axis=2), 1e-6)[..., None]
im = IMG.astype(np.float32); near = np.zeros((1254, 1254), np.uint8); cv2.fillPoly(near, [np.array([(563, 1170), (569, 1162), (591, 1155), (604, 1150), (626, 1130), (644, 1114), (655, 1104), (661, 1108), (669, 1123), (690, 1134), (701, 1127), (708, 1119), (713, 1117), (717, 1123), (721, 1144), (726, 1161), (729, 1175), (721, 1184), (700, 1188), (650, 1190), (610, 1190), (583, 1186), (570, 1180)])], 1)
def cut(poly): k = np.zeros((1254, 1254), np.uint8); cv2.fillPoly(k, [np.array(poly)], 1); y0 = 1060; return np.vstack([np.zeros((y0, 1254, 3), np.float32), pull(im[y0:], k[y0:].astype(np.float32))])
A = pull(im[1060:], near[1060:].astype(np.float32)); Fr = cut([(314, 1102), (322, 1094), (338, 1094), (345, 1104), (346, 1112), (354, 1122), (357, 1140), (368, 1165), (369, 1184), (360, 1188), (310, 1188), (305, 1182), (306, 1165), (304, 1140), (305, 1118)]); Bk = cut([(1092, 1114), (1106, 1114), (1116, 1128), (1121, 1130), (1126, 1145), (1129, 1165), (1130, 1182), (1120, 1187), (1080, 1187), (1077, 1180), (1080, 1160), (1081, 1138)])
rm = lambda I, x, y: cv2.remap(I, x.astype(np.float32), y.astype(np.float32), cv2.INTER_CUBIC, borderMode=1); ca, cf, cb = rm(A, pr[..., 1], pr[..., 2]-1060), rm(Fr, 337+pr[..., 0], np.minimum(pr[..., 2]-3, 1186)), rm(Bk, 1103-pr[..., 0], np.minimum(pr[..., 2]-3, 1186))
side = s01(.35, .7, np.abs(n[..., 0]))[..., None]; hb = (s01(690, 712, pr[..., 1])*1.)[..., None]; c = ca*side+(1-side)*(cf*(1-hb)+cb*hb); ud = s01(-.85, -.98, n[..., 2])[..., None]; c = c*(1-ud)+np.array([176, 178, 180])*ud; stx = np.where((sm > 0)[..., None], c, 235).clip(0, 255).astype(np.uint8); cv2.imwrite(W_+'/giay.png', stx)
# ---- ghi GLB
def part(nme, V, N, T, U, W, tex, q=93):
    if (np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])*N[T[:, 0]]).sum() < 0: T, U = T[:, ::-1], U[:, ::-1]
    key = np.c_[T.reshape(-1, 1), np.round(U.reshape(-1, 2)*65536)].astype(np.int64); _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); vi = T.ravel()[fi]; uv = U.reshape(-1, 2)[fi].astype('<f4').copy(); uv[:, 1] = 1-uv[:, 1]
    if tex is not None: J['images'].append(dict(bufferView=bv(cv2.imencode('.jpg', tex, [1, q])[1].tobytes()), mimeType='image/jpeg')); J['textures'].append(dict(sampler=0, source=len(J['images'])-1)); J['materials'].append(dict(name=nme, doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(J['textures'])-1), metallicFactor=0), extensions=dict(KHR_materials_unlit={})))
    J['meshes'].append(dict(name=nme, primitives=[dict(attributes=dict(POSITION=add(up(V[vi]), 'VEC3', 5126, mm=True), NORMAL=add(up(N[vi]), 'VEC3', 5126), TEXCOORD_0=add(uv, 'VEC2', 5126), **skin(W[vi])), indices=add(inv.reshape(-1, 1).astype('<u4'), 'SCALAR', 5125, 34963), material=len(J['materials'])-1)])); J['nodes'].append(dict(name=nme, mesh=len(J['meshes'])-1))
part('than', V, N, T, U, W, tex)
for s, sg in (('_l', 1), ('_r', -1)):
    w = np.zeros((len(SV), len(names))); k = s01(612, 588, SP[:, 1]); w[:, ix('foot'+s)] = 1-k; w[:, ix('ball'+s)] = k; part('giay'+s, SV*[sg, 1, 1], SN*[sg, 1, 1], ST, SU[ST], w, stx if sg == 1 else None)
nM = len(J['nodes']); HJ = up(H); ib = np.tile(np.eye(4, dtype='<f4'), (len(names), 1, 1)); ib[:, 3, :3] = -HJ
for i, n in enumerate(names): J['nodes'].append(dict(name=n, translation=(HJ[i]-(HJ[par[i]] if par[i] >= 0 else 0)).tolist(), **({'children': [nM+int(c) for c in np.flatnonzero(par == i)]} if (par == i).any() else {})))
J['skins'] = [dict(inverseBindMatrices=add(ib.reshape(-1, 16), 'MAT4', 5126, None), joints=list(range(nM, nM+len(names))), skeleton=nM)]
for i in range(nM): J['nodes'][i]['skin'] = 0
J['scenes'][0]['nodes'] = list(range(nM))+[nM+i for i in range(len(names)) if par[i] < 0]
# bo du lieu cu khong con dung: dong goi lai
usedA = sorted({a for m in J['meshes'] for p in m['primitives'] for a in [*p['attributes'].values(), p['indices'], *(t['POSITION'] for t in p.get('targets', []))]} | {J['skins'][0]['inverseBindMatrices']}); ma = {a: i for i, a in enumerate(usedA)}; bvs = []; nb_ = bytearray()
def mv(i): v = dict(J['bufferViews'][i]); d = B_[v['byteOffset']:v['byteOffset']+v['byteLength']]; nb_.extend(b'\0'*(-len(nb_) % 4)); v['byteOffset'] = len(nb_); nb_.extend(d); bvs.append(v); return len(bvs)-1
J['accessors'] = [dict(J['accessors'][a], bufferView=mv(J['accessors'][a]['bufferView'])) for a in usedA]
for m in J['meshes']:
    for p in m['primitives']:
        p['attributes'] = {k: ma[v] for k, v in p['attributes'].items()}; p['indices'] = ma[p['indices']]
        for t in p.get('targets', []): t['POSITION'] = ma[t['POSITION']]
J['skins'][0]['inverseBindMatrices'] = ma[J['skins'][0]['inverseBindMatrices']]
for i in J['images']: i['bufferView'] = mv(i['bufferView'])
J['bufferViews'] = bvs; nb_.extend(b'\0'*(-len(nb_) % 4)); J['buffers'] = [dict(byteLength=len(nb_))]; j = json.dumps(J).encode(); j += b' '*(-len(j) % 4)
open(sys.argv[1], 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(j)+len(nb_))+struct.pack('<I4s', len(j), b'JSON')+j+struct.pack('<I4s', len(nb_), b'BIN\0')+bytes(nb_)); print('tam giac', sum(J['accessors'][m['primitives'][0]['indices']]['count']//3 for m in J['meshes']), 'MB', round(os.path.getsize(sys.argv[1])/1e6, 2))
