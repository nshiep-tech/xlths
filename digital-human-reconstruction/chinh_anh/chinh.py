"""Chinh dau nhan vat cho khop 3 anh mau bang PyTorch: goc may anh, khoi mat, anh sang tung anh va MOT lop mau da duy nhat.
   python chinh.py ca.npz thu_muc_ra      Bien: IT (so vong), CFG (so cau hinh), PX (diem anh moi vong), GIAY (gioi han thoi gian)
   10% o anh (32x32) giu lai, khong dung khi toi uu, chi de cham diem."""
import sys, os, json, time, io, numpy as np, torch, torch.nn.functional as F, cv2
from numba import njit
dv = 'cuda' if torch.cuda.is_available() else 'cpu'; Q = np.load(sys.argv[1]); out = sys.argv[2]; IT = int(os.environ.get('IT', 300)); PX = int(os.environ.get('PX', 200000 if dv == 'cuda' else 24000)); NC = int(os.environ.get('CFG', 1)); GIAY = float(os.environ.get('GIAY', 1e9)); S = 1254; t_ = lambda a, d=torch.float32: torch.as_tensor(np.asarray(a), dtype=d, device=dv)
X, T, U, M = Q['X'], Q['T'], Q['U'], Q['M']; C0 = t_(Q['C0']); DIST = float(Q['DIST']); VW = ['front', 'quarter', 'left']; im = {v: cv2.imdecode(Q['im_'+v], 1) if 'im_'+v in Q else cv2.imread(f"{os.environ['ANH']}/{v}.png") for v in VW}; bit = lambda k: np.unpackbits(Q[k])[:S*S].reshape(S, S)
@njit(cache=True)
def quet(P, D, T, n=1254):
    zb = np.full((n, n), 1e9); o = np.full((n, n), -1)
    for k in range(len(T)):
        ax, ay = P[T[k, 0]]; bx, by = P[T[k, 1]]; cx, cy = P[T[k, 2]]; d = (bx-ax)*(cy-ay)-(cx-ax)*(by-ay)
        if abs(d) < 1e-9: continue
        for y in range(max(0, int(min(ay, by, cy))), min(n-1, int(max(ay, by, cy))+1)+1):
            for x in range(max(0, int(min(ax, bx, cx))), min(n-1, int(max(ax, bx, cx))+1)+1):
                w2 = ((x-ax)*(cy-ay)-(cx-ax)*(y-ay))/d; w3 = ((bx-ax)*(y-ay)-(x-ax)*(by-ay))/d; w1 = 1-w2-w3
                if w1 < -1e-6 or w2 < -1e-6 or w3 < -1e-6: continue
                z = w1*D[T[k, 0]]+w2*D[T[k, 1]]+w3*D[T[k, 2]]
                if z < zb[y, x]: zb[y, x] = z; o[y, x] = k
    return zb, o
def rod(r): a = r.norm()+1e-9; k = r/a; K = torch.stack([torch.stack([k[0]*0, -k[2], k[1]]), torch.stack([k[2], k[0]*0, -k[0]]), torch.stack([-k[1], k[0], k[0]*0])]); return torch.eye(3, device=dv)+torch.sin(a)*K+(1-torch.cos(a))*K@K
def chieu(X, p): Y = (X-C0)@rod(p[:3]).T; q = p[5]*DIST/(DIST+Y[:, 1]); return torch.stack([p[3]+q*Y[:, 0], p[4]-q*Y[:, 2]], 1), Y[:, 1]
def phap(X): 
    a, b, c = X[Tt[:, 0]], X[Tt[:, 1]], X[Tt[:, 2]]; n = torch.linalg.cross(b-a, c-a); o = torch.zeros_like(X); [o.index_add_(0, Tt[:, i], n) for i in range(3)]; return F.normalize(o*DAU, dim=1)
Xt, Tt, Ut, Mt = t_(X), t_(T, torch.long), t_(U), t_(M, torch.long); DAU = 1.; DAU = float(torch.sign((phap(Xt)*t_(Q['N'])).sum(1).mean())); cho = t_(Q['cho'])[:, None]
# nut dieu khien: 1 nut / 9 mm, moi dinh lay trung binh trong so Gauss -> bien dang luon tron
rn = np.random.default_rng(0); ix = np.where(Q['cho'] > .02)[0]; nut = [ix[0]]; d_ = np.linalg.norm(X[ix]-X[nut[0]], axis=1)
while d_.max() > .009: j = d_.argmax(); nut.append(ix[j]); d_ = np.minimum(d_, np.linalg.norm(X[ix]-X[ix[j]], axis=1))
Dn = np.linalg.norm(X[:, None]-X[nut][None], axis=2); Wn = np.exp(-(Dn/.010)**2/2)*(Dn < .035); Wn = t_(Wn/np.maximum(Wn.sum(1, keepdims=True), 1e-6)); An = np.linalg.norm(X[nut][:, None]-X[nut][None], axis=2); ea, eb = np.where((An < .016) & (An > 0)); print('nut', len(nut), 'may', dv, flush=True)
TOI = float(os.environ.get('TOI_MM', 7))/1e3; bien = lambda d: Wn@(TOI*d/torch.sqrt(TOI**2+(d**2).sum(1, keepdim=True)))*cho          # moi nut dich toi da TOI
CA = t_(np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]).astype(np.int64), 1), axis=0), torch.long); L0 = (Xt[CA[:, 0]]-Xt[CA[:, 1]]).norm(dim=1).clamp(min=2e-4)
gian = lambda Xn: (Xn[CA[:, 0]]-Xn[CA[:, 1]]).norm(dim=1)/L0-1            # do gian tung canh luoi
giu = np.kron(np.random.default_rng(5).random((40, 40)) < .1, np.ones((32, 32), bool))[:S, :S]
def len_mau(im): return t_(im.astype(np.float32)/255).permute(2, 0, 1)[None]
def lay(img, xy): return F.grid_sample(img, (xy/(S-1)*2-1)[None, None], align_corners=True, mode='bilinear', padding_mode='border')[0, :, 0].T
def sdf(m): return cv2.distanceTransform(1-m, 2, 5)-cv2.distanceTransform(m, 2, 5)
I = {v: len_mau(im[v]) for v in VW}; DA = {v: bit('da_'+v) for v in VW}; SD = {v: t_(sdf(bit('fg_'+v)))[None, None] for v in VW}; TO = {v: bit('toc_'+v) for v in VW}; SDn = {v: SD[v][0, 0].cpu().numpy() for v in VW}
KX = [(v, 1.) for v in VW]+[('quarter', -1.), ('left', -1.)]                  # soi guong: ben phai khong co anh, trong so thap
class Anh(torch.nn.Module):
    """mau da nhieu tang: tang tho lan rong (lap cho khuat), tang min giu chi tiet"""
    def __init__(s, n): super().__init__(); s.p = torch.nn.ParameterList([torch.nn.Parameter(torch.zeros(1, 3, k, k)) for k in (8, 16, 32, 64, 128, 256, 512, 1024, 2048) if k <= n]); s.nen = torch.nn.Parameter(torch.tensor([.72, .76, .87]))
    def forward(s, uv): g = (uv*2-1)[None, None]; return s.nen+sum(F.grid_sample(p, g, align_corners=False, padding_mode='border')[0, :, 0].T for p in s.p)
    def bang(s, n): return (s.nen[None, :, None, None]+sum(F.interpolate(p, (n, n), mode='bilinear', align_corners=False) for p in s.p))[0].permute(1, 2, 0)
def cau(n): x, y, z = n.T; return torch.stack([x, y, z, x*y, y*z, x*z, x*x-y*y, 3*z*z-1], 1)
def bary(P, tr, xy): a, b, c = P[tr[:, 0]], P[tr[:, 1]], P[tr[:, 2]]; d = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1]); x, y = xy.T; w2 = ((x-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(y-a[:, 1]))/d; w3 = ((b[:, 0]-a[:, 0])*(y-a[:, 1])-(x-a[:, 0])*(b[:, 1]-a[:, 1]))/d; return torch.stack([1-w2-w3, w2, w3], 1).clamp(-.2, 1.2)
# canh chung giua hai manh UV (va duong cat): cung diem 3D phai cung mau
E = {}; [E.setdefault((min(a, b), max(a, b)), []).append((k, i)) for k in range(len(T)) for i, (a, b) in enumerate(((T[k, 0], T[k, 1]), (T[k, 1], T[k, 2]), (T[k, 2], T[k, 0])))]; duong = []
for (a, b), l in E.items():
    if len(l) == 2:
        r = []
        for k, i in l: ua, ub = U[k, i], U[k, (i+1) % 3]; r.append((ua, ub, M[k]) if T[k, i] == a else (ub, ua, M[k]))
        if r[0][2] != r[1][2] or np.abs(r[0][0]-r[1][0]).max() > 1e-4 or np.abs(r[0][1]-r[1][1]).max() > 1e-4: duong.append(r)
SA = t_([[*r[0][0], *r[0][1], *r[1][0], *r[1][1]] for r in duong]); SM = t_([[r[0][2], r[1][2]] for r in duong], torch.long); print('canh ghep', len(duong), flush=True)
UVO = {}
def o_mau(i, n):
    """moi diem cua bang mau i thuoc tam giac nao, toa do trong tam"""
    if (i, n) not in UVO: k = np.where(M == i)[0]; P = U[k].reshape(-1, 2)*n-.5; _, o = quet(P.astype(float), np.zeros(len(P)), np.arange(len(P)).reshape(-1, 3), n); y, x = np.where(o >= 0); t = k[o[y, x]]; UVO[i, n] = (t_(y, torch.long), t_(x, torch.long), t_(t, torch.long), bary(t_(U.reshape(-1, 2)*n-.5), t_(np.arange(3*len(T)).reshape(-1, 3)[t], torch.long), t_(np.c_[x, y])))
    return UVO[i, n]
def ghep(i, n, Xn, N, cam, sh, dich, cf, bo=False):
    """ghep mau tu cac anh theo do doc mau (Poisson): giu chi tiet tung anh, mau nen theo anh truoc, cho khuat lap min"""
    y, x, t, w = o_mau(i, n); p = (Xn[Tt[t]]*w[..., None]).sum(1); nn = F.normalize((N[Tt[t]]*w[..., None]).sum(1), dim=1); C, A = [], []
    for v, sg in KX:
        s = t_([sg, 1, 1]); q = p*s; ns = nn*s; P, D = chieu(q, cam(v)); PX_, DX = chieu(Xn, cam(v)); z, _ = quet(PX_.cpu().numpy().astype(float), DX.cpu().numpy().astype(float), T); can = C0+rod(cam(v)[:3]).T@t_([0, -DIST, 0]); c = (F.normalize(can-q, dim=1)*ns).sum(1); z = t_(np.minimum(z, 9))[None, None]; da_ = DA[v]*(1-giu) if bo else DA[v]; da_ = cv2.GaussianBlur(cv2.erode(da_.astype(np.uint8), np.ones((5, 5))).astype(np.float32), (0, 0), 1.5); a = lay(I[v], P+dich(v, P)); 
        if v in sh: a = a*torch.exp(-(sh[v][0]+cau(ns)@sh[v][1:]))
        r = ((c-.12)/.88).clamp(0, 1)**cf['mu']*((lay(z, P)[:, 0]+.004-D)/.002).clamp(0, 1)*((lay(t_(da_)[None, None], P)[:, 0]-.5)*2).clamp(0, 1)*(1.15 if v == 'front' else 1)*(1 if sg > 0 else .25); b = torch.zeros(n, n, 3, device=dv); g = torch.zeros(n, n, device=dv); b[y, x] = a; g[y, x] = r; C.append(b); A.append(g)
    A = torch.stack(A); C = torch.stack(C); co = torch.zeros(n, n, device=dv); co[y, x] = 1; W2 = A**2; gx = lambda B: B[:, 1:]-B[:, :-1]; gy = lambda B: B[1:]-B[:-1]
    wx = torch.minimum(W2[:, :, 1:], W2[:, :, :-1]); wy = torch.minimum(W2[:, 1:], W2[:, :-1]); Gx = (wx[..., None]*(C[:, :, 1:]-C[:, :, :-1])).sum(0)/(wx.sum(0)[..., None]+1e-5); Gy = (wy[..., None]*(C[:, 1:]-C[:, :-1])).sum(0)/(wy.sum(0)[..., None]+1e-5)
    la = torch.tensor([1., .1, .1, .02, .02], device=dv)[:, None, None]*W2.clamp(max=1); lb = (la*cf['nen']).sum(0); tg = (la[..., None]*C).sum(0)/(la.sum(0)[..., None]+1e-6); return Gx, Gy, lb, tg, co
def giai(Gx, Gy, lb, tg, x0, it):
    n = len(lb); lb = lb[..., None]+1e-7; dg = 4+lb
    def A_(x): r = lb*x; e = x[:, 1:]-x[:, :-1]; r = r.clone(); r[:, 1:] += e; r[:, :-1] -= e; e = x[1:]-x[:-1]; r[1:] += e; r[:-1] -= e; return r
    b = lb*tg; b[:, 1:] += Gx; b[:, :-1] -= Gx; b[1:] += Gy; b[:-1] -= Gy; x = x0; r = b-A_(x); z = r/dg; p = z; rz = (r*z).sum((0, 1))
    for _ in range(it): Ap = A_(p); a = rz/((p*Ap).sum((0, 1))+1e-20); x = x+a*p; r = r-a*Ap; z = r/dg; r2 = (r*z).sum((0, 1)); p = z+r2/(rz+1e-20)*p; rz = r2
    return x
def bang_mau(i, n, *a, **k):
    x = None
    for m in [l for l in (64, 128, 256, 512, 1024, 2048) if l <= n]: H = ghep(i, m, *a, **k); x = (H[3]*(H[2] > 1e-6)[..., None]+(H[3][H[2] > 1e-5].mean(0) if x is None else 0)*(H[2] <= 1e-6)[..., None]) if x is None else F.interpolate(x.permute(2, 0, 1)[None], (m, m), mode='bicubic', align_corners=False)[0].permute(1, 2, 0); x = giai(*H[:4], x, 400 if m == 64 else 120)
    return x
def chay(cf, it):
    torch.manual_seed(1); tex = torch.nn.ModuleList([Anh(512), Anh(256)]).to(dv); d = torch.nn.Parameter(torch.zeros(len(nut), 3, device=dv)); dp = {v: torch.nn.Parameter(torch.zeros(6, device=dv)) for v in VW[1:]}; sh = {v: torch.nn.Parameter(torch.zeros(9, 3, device=dv)) for v in VW[1:]}; fl = {v: torch.nn.Parameter(torch.zeros(1, 2, 24, 24, device=dv)) for v in VW}; F0 = {v: t_(Q['off_'+v]).permute(2, 0, 1)[None] for v in VW}; po = {v: t_(Q['po_'+v]) for v in VW}; tl = t_([.02, .02, .02, 6, 6, 40])
    muc = [dict(params=[p], lr=.012*(.75**max(0, i-3))) for t in tex for i, p in enumerate(t.p)]+[dict(params=[t.nen for t in tex], lr=.003), dict(params=[d], lr=cf['lrd']), dict(params=list(dp.values()), lr=.01), dict(params=list(sh.values()), lr=.004), dict(params=list(fl.values()), lr=.05)]; op = torch.optim.Adam(muc, betas=(.9, .98)); lr0 = [g['lr'] for g in op.param_groups]; B = {}; g_ = torch.Generator().manual_seed(2)
    cam = lambda v: po[v]+(dp[v]*tl if v in dp else 0)
    def dat():
        """ve lai: diem anh nao thay tam giac nao, goc nhin bao nhieu"""
        with torch.no_grad():
            Xn = Xt+bien(d); N = phap(Xn); R = {}; Wm = torch.zeros(len(X), device=dv)
            for v, sg in KX:
                s = t_([sg, 1, 1]); P, D = chieu(Xn*s, cam(v)); z, o = quet(P.cpu().numpy().astype(float), D.cpu().numpy().astype(float), T); can = C0+rod(cam(v)[:3]).T@t_([0, -DIST, 0]); c = (F.normalize(can-Xn*s, dim=1)*(N*s)).sum(1); pn = P.round().long().clamp(0, S-1).cpu().numpy(); thay = t_(z[pn[:, 1], pn[:, 0]]+.004 > D.cpu().numpy()).bool(); w = torch.where(thay & (c > .12), c.clamp(0, 1)**cf['mu'], torch.zeros_like(c))*(1. if sg > 0 else .12)*(1.15 if v == 'front' else 1); w = w*t_(DA[v][pn[:, 1], pn[:, 0]]); Wm = torch.maximum(Wm, w); R[v, sg] = (P, o, c, w, thay, pn)
            for (v, sg), (P, o, c, w, thay, pn) in R.items():
                y, x = np.where((DA[v] > 0) & (o >= 0)); k = t_(o[y, x], torch.long); xy = t_(np.c_[x, y]); wv = (c.clamp(min=0)**cf['mu'])*(1. if sg > 0 else .12)*(1.15 if v == 'front' else 1); r = (wv/(torch.maximum(Wm, wv)+1e-3)); ba = bary(P, Tt[k], xy); W = ((r[Tt[k]]*ba).sum(1).clamp(0, 1)**2)*((c[Tt[k]]*ba).sum(1) > .15); j = W > .01; h = t_(giu[y, x]).bool()
                e = c.cpu().numpy(); ria = np.where((np.abs(e) < .2) & thay.cpu().numpy() & (TO[v][pn[:, 1], pn[:, 0]] == 0) & (pn[:, 1] < 900) & (np.abs(SDn[v][pn[:, 1], pn[:, 0]]) < 28))[0] if sg > 0 else np.zeros(0, int); B[v, sg] = (k[j & ~h], xy[j & ~h], W[j & ~h], t_(ria, torch.long), k[j & h], xy[j & h])
    dich = lambda v, xy: lay(F.interpolate(F0[v], (96, 96), mode='bilinear', align_corners=True), xy)+lay(fl[v], xy)*4
    def mau(v, sg, Xn, N, k, xy, sang=True):
        P, _ = chieu(Xn*t_([sg, 1, 1]), cam(v)); tr = Tt[k]; w = bary(P, tr, xy); uv = (Ut[k]*w[..., None]).sum(1); m = Mt[k]; c = torch.zeros(len(k), 3, device=dv); 
        for i in (0, 1): c = c.index_put((torch.where(m == i)[0],), tex[i](uv[m == i])) if (m == i).any() else c
        if v in sh and sang: n = F.normalize((N[tr]*w[..., None]).sum(1), dim=1)*t_([sg, 1, 1]); c = c*torch.exp(sh[v][0]+cau(n)@sh[v][1:])
        o = dich(v, xy); return c, lay(I[v], xy+o), P
    dat(); t0 = time.time()
    for i in range(it):
        if i and i % max(50, it//15) == 0: dat()
        f = i/it; [g.__setitem__('lr', l*(min(1, (i+1)/20)*(.5+.5*np.cos(np.pi*f))+.02)) for g, l in zip(op.param_groups, lr0)]; Xn = Xt+bien(d); N = phap(Xn); L = 0
        for (v, sg), (k, xy, W, ria, *_) in B.items():
            if len(k) < 100: continue
            j = torch.randint(len(k), (min(PX, len(k)) if sg > 0 else PX//3,), generator=g_).to(dv); c, a, P = mau(v, sg, Xn, N, k[j], xy[j]); L = L+(W[j, None]*torch.sqrt((c-a)**2+1e-4)).mean()*(1 if sg > 0 else .3)
            if len(ria): s = lay(SD[v], P[ria]); L = L+cf['vien']*(torch.sqrt((s/8)**2+.01).clamp(max=3)).mean()
        dd = (d[ea]-d[eb])/.009; L = L+cf['gian']*(gian(Xn)**2).mean()+cf['tron']*(dd**2).mean()+cf['be']*(d/.004).pow(2).mean()+.02*sum((p**2).mean() for p in dp.values())+sum(.02*(p[0]**2).mean()+.05*(p[1:]**2).mean() for p in sh.values())
        for p in fl.values(): L = L+.02*((p[..., 1:]-p[..., :-1])**2).mean()+.02*((p[..., 1:, :]-p[..., :-1, :])**2).mean()+.0005*(p**2).mean()
        for t in tex:
            for p in t.p: n = p.shape[-1]; L = L+cf['min']*((((p[..., 1:]-p[..., :-1])**2).mean()+((p[..., 1:, :]-p[..., :-1, :])**2).mean())+.3*(p**2).mean())*(n/64)**.5
        j = torch.randint(len(SA), (min(4000, 4*len(SA)),), generator=g_).to(dv); r = torch.rand(len(j), 1, device=dv); a = SA[j, :2]*(1-r)+SA[j, 2:4]*r; b = SA[j, 4:6]*(1-r)+SA[j, 6:]*r; ca, cb = [sum((SM[j, q] == i)[:, None]*tex[i](u) for i in (0, 1)) for q, u in ((0, a), (1, b))]; L = L+.6*(ca-cb).abs().mean()
        op.zero_grad(); L.backward(); op.step()
        if i % max(1, it//6) == 0 or i == it-1: print(f"  {i} mat={float(L.detach()):.4f} dich_mm={float((bien(d)).detach().norm(dim=1).max())*1e3:.1f} {time.time()-t0:.0f}s", flush=True)
    dat(); r = {}
    with torch.no_grad():
        Xn = Xt+bien(d); N = phap(Xn)
        n_ = int(os.environ.get('BANG', 2048)); tx = [bang_mau(q, n_//(1+q)//2, Xn, N, cam, sh, dich, cf, bo=True) for q in (0, 1)]
        class C_:
            def __init__(s, x): s.x = x.permute(2, 0, 1)[None]
            def __call__(s, uv): return F.grid_sample(s.x, (uv*2-1)[None, None], align_corners=False, padding_mode='border')[0, :, 0].T
        tex = [C_(x) for x in tx]
        for v in VW: *_, k, xy = B[v, 1.]; c, a, P = mau(v, 1., Xn, N, k, xy); r['lech_'+v] = float((c-a).abs().mean()*255); ria = B[v, 1.][3]; r['vien_'+v+'_mm'] = float(lay(SD[v], P[ria]).abs().median()/cam(v)[5]*1000) if len(ria) else 0.
        r['diem'] = sum(r['lech_'+v] for v in VW)+2*sum(r['vien_'+v+'_mm'] for v in VW); r['gian95'] = float(gian(Xn).abs()[cho[CA[:, 0], 0] > .1].quantile(.95)); r['diem'] += 20*max(0, r['gian95']-.12); r['dich_max_mm'] = float((Xn-Xt).norm(dim=1).max()*1e3); r['dich_tb_mm'] = float((Xn-Xt).norm(dim=1)[cho[:, 0] > .5].mean()*1e3); luu = dict(dX=(Xn-Xt).cpu().numpy(), **{'po_'+v: cam(v).cpu().numpy() for v in VW}, tex_mat=(bang_mau(0, n_, Xn, N, cam, sh, dich, cf).clamp(0, 1)*255).byte().cpu().numpy(), tex_gay=(bang_mau(1, n_//2, Xn, N, cam, sh, dich, cf).clamp(0, 1)*255).byte().cpu().numpy(), **{'sh_'+v: sh[v].cpu().numpy() for v in sh})
    return r, luu
def goc():
    """diem cua ban hien tai (truoc khi chinh), cung cac diem giu lai"""
    r = {}; tx = [len_mau(cv2.imdecode(Q['tex_'+k], 1)) for k in ('mat', 'gay')]
    with torch.no_grad():
        for v in VW:
            p = t_(Q['po_'+v]); P, D = chieu(Xt, p); z, o = quet(P.cpu().numpy().astype(float), D.cpu().numpy().astype(float), T); y, x = np.where((DA[v] > 0) & (o >= 0) & giu); k = t_(o[y, x], torch.long); xy = t_(np.c_[x, y]); w = bary(P, Tt[k], xy); uv = (Ut[k]*w[..., None]).sum(1); can = C0+rod(p[:3]).T@t_([0, -DIST, 0]); c_ = (F.normalize(can-Xt, dim=1)*phap(Xt)).sum(1); j = (c_[Tt[k]]*w).sum(1) > .3; c = sum((Mt[k] == i)[:, None]*F.grid_sample(tx[i], (uv*t_([1, -1])+t_([0, 1]))[None, None]*2-1, align_corners=False)[0, :, 0].T for i in (0, 1)); a = lay(I[v], xy+lay(t_(Q['off_'+v]).permute(2, 0, 1)[None], xy)); r['lech_'+v] = float((c-a)[j].abs().mean()*255)
    return r
if __name__ == '__main__':
    os.makedirs(out, exist_ok=True); r0 = goc() if 'tex_mat' in Q else {}; print('truoc', {k: round(x, 2) for k, x in r0.items()}, flush=True); KQ = [dict(ten='truoc', **r0)]; tot = 1e9; t0 = time.time(); C = [dict(lrd=3e-4, tron=.02, be=.004, vien=.02, mu=4, min=.02, nen=.003, gian=.5)]; r = np.random.default_rng(11)
    while len(C) < NC: C.append(dict(lrd=float(r.choice([1e-4, 3e-4, 6e-4])), tron=float(r.choice([.008, .02, .06])), be=float(r.choice([.001, .004, .015])), vien=float(r.choice([.01, .02, .05])), mu=int(r.choice([3, 4, 6])), min=float(r.choice([.007, .02, .06])), nen=float(r.choice([.001, .003, .01])), gian=float(r.choice([.2, .5, 1.5]))))
    for i, cf in enumerate(C):
        if time.time()-t0 > GIAY: break
        print('cau hinh', i, cf, flush=True); x, luu = chay(cf, IT); print(' ->', {k: round(a, 2) for k, a in x.items()}, flush=True); KQ.append(dict(ten=i, cf=cf, **x)); json.dump(KQ, open(out+'/diem.json', 'w'), indent=1)
        if x['diem'] < tot: tot = x['diem']; np.savez_compressed(out+'/chinh.npz', **{k: a for k, a in luu.items() if k[:3] != 'tex'}); [cv2.imwrite(f'{out}/{k}.jpg', a[::-1], [1, 97]) for k, a in luu.items() if k[:3] == 'tex']; print('   tot nhat', flush=True)
