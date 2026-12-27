"""Tu nan mo hinh cho khop 3 anh (truoc, trai, sau) bang giai nguoc co dao ham, PyTorch thuan, khong can thu vien ve hinh.
   Tim dong thoi: do lech hinh dang chung (min, doi xung hai ben) + tu the rieng tung anh (vi 3 anh dung hoi khac nhau).
   Giu lai 20% vien anh khong cho may nhin de cham diem, chon cau hinh theo phan giu lai.   python nan.py du_lieu.npz thu_muc_ra"""
import sys, os, json, time, math, numpy as np, torch
inp, ra = sys.argv[1:3]; os.makedirs(ra, exist_ok=True); dv = 'cuda' if torch.cuda.is_available() else 'cpu'; IT = int(os.environ.get('IT', 1500)); CFG = int(os.environ.get('CFG', 12)); GIAY = float(os.environ.get('GIAY', 3600)); T0 = time.time()
Z = np.load(inp); t = lambda k, d=torch.float32: torch.tensor(Z[k], dtype=d, device=dv); V, H, W, T = t('V'), t('H'), t('W'), t('T', torch.long); names = [str(x) for x in Z['names']]; par = Z['par']; cxf, cxs, sx, S, FL = [float(x) for x in Z['C']]; n = len(V); VIEW = ('truoc', 'trai', 'sau'); R0 = t('R_truoc'); print(dv, 'dinh', n, 'tam giac', len(T), flush=True)
def interp(x, xp, fp): i = torch.clamp(torch.searchsorted(xp, x.detach().contiguous())-1, 0, len(xp)-2); return fp[i]+(x-xp[i])*(fp[i+1]-fp[i])/(xp[i+1]-xp[i])
def chieu(P, k): r = FL-P[:, 2]/S; r = r if k == 'truoc' else interp(r, R0, t('R_'+k)); x = cxf+P[:, 0]/S if k == 'truoc' else cxs-P[:, 0]/S if k == 'sau' else sx+P[:, 1]/S; z = P[:, 1] if k == 'truoc' else -P[:, 1] if k == 'sau' else -P[:, 0]; return torch.stack([x, r], 1), z
# ---- lam min: delta = (I + lam L)^-2 u
e = torch.cat([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); A = torch.zeros(n, n, device=dv); A[e[:, 0], e[:, 1]] = 1; A[e[:, 1], e[:, 0]] = 1; L = torch.diag(A.sum(1))-A; Ls = L.to_sparse(); dg = A.sum(1)[:, None]; del A
KS = {}
def Kinv(lam):
    if lam not in KS: KS.clear(); KS[lam] = torch.linalg.inv(torch.eye(n, device=dv)+lam*L)
    return KS[lam]
doi = torch.cat([torch.cdist(q*torch.tensor([-1., 1, 1], device=dv), V).argmin(1) for q in V.split(2000)]); G = torch.tensor([-1., 1, 1], device=dv)
tay = [i for i, k in enumerate(names) if any(q in k for q in ('upperarm', 'lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb'))]; aw = W[:, tay].sum(1); zr = FL-V[:, 2]/S; ss = lambda a, b, x: (lambda s: s*s*(3-2*s))(torch.clamp((x-a)/(b-a), 0, 1)); vung = (ss(240, 285, zr)*ss(1068, 1040, zr))[:, None]
ngon = [i for i, k in enumerate(names) if any(q in k for q in ('index', 'middle', 'ring', 'pinky', 'thumb'))]; bt_ = [i for i, k in enumerate(names) if k.startswith('hand')]; vung = vung*(1-ss(0., .3, W[:, ngon].sum(1))[:, None])*(1-.7*W[:, bt_].sum(1)[:, None])          # ngon tay: chi xoay khop, khong nan hinh
E0 = torch.unique(torch.sort(e, 1)[0], dim=0); l0 = (V[E0[:, 0]]-V[E0[:, 1]]).norm(dim=1)+1e-6; gian = lambda P: (P[E0[:, 0]]-P[E0[:, 1]]).norm(dim=1)/l0-1
TL = [i for i in ngon+bt_ if names[i].endswith('_l')]; TR = [names.index(names[i][:-2]+'_r') for i in TL]                      # co va co chan giu nguyen (da khop dau, giay)
khop = [i for i, k in enumerate(names) if k != 'Root' and 'ball' not in k and 'head' not in k and 'neck' not in k]; tyle = torch.tensor([.12 if any(q in names[i] for q in ('index', 'middle', 'ring', 'pinky', 'thumb')) else .25 if i in tay else .12 for i in khop], device=dv)[:, None]
def rod(w): a = torch.sqrt((w*w).sum(-1)+1e-12)[..., None, None]; o = torch.zeros_like(w[..., 0]); K = torch.stack([torch.stack([o, -w[..., 2], w[..., 1]], -1), torch.stack([w[..., 2], o, -w[..., 0]], -1), torch.stack([-w[..., 1], w[..., 0], o], -1)], -2); return torch.eye(3, device=dv)+torch.sin(a)/a*K+(1-torch.cos(a))/a**2*(K@K)
thu = sorted(range(len(names)), key=lambda i: (lambda f: f(f, i))(lambda f, j: 0 if par[j] < 0 else 1+f(f, par[j])))
def tay_chung(P, w0):
    """tu the ban tay dung chung 3 anh, doi xung hai ben; tra ve ca khop moi"""
    r = torch.zeros(len(names), 3, device=dv).index_put((torch.tensor(TL+TR, device=dv),), torch.cat([w0, w0*torch.tensor([1., -1, -1], device=dv)])*.35); return lbs(P, rod(r))
def lbs(P, R):
    M, O = [None]*len(names), [None]*len(names)
    for j in thu: p = int(par[j]); M[j], O[j] = (R[j], H[j]) if p < 0 else (M[p]@R[j], O[p]+M[p]@(H[j]-H[p]))
    M, O = torch.stack(M), torch.stack(O); return torch.einsum('vj,jab,vb->va', W, M, P)+W@(O-torch.einsum('jab,jb->ja', M, H)), O
def dang(P, w, tr, HD):
    """skinning tuyen tinh voi goc xoay nho tung khop"""
    r = torch.zeros(len(names), 3, device=dv).index_put((torch.tensor(khop, device=dv),), w*tyle); R = rod(r); M, O = [None]*len(names), [None]*len(names)
    for j in thu: p = int(par[j]); M[j], O[j] = (R[j], HD[j]) if p < 0 else (M[p]@R[j], O[p]+M[p]@(HD[j]-HD[p]))
    M, O = torch.stack(M), torch.stack(O); return torch.einsum('vj,jab,vb->va', W, M, P)+W@(O-torch.einsum('jab,jb->ja', M, HD))+tr
# ---- ve bang rai diem day tren tam giac
g = 9; B = torch.tensor([[(i+1/3)/g, (j+1/3)/g] for i in range(g) for j in range(g-i)], device=dv); B = torch.cat([1-B.sum(1, keepdim=True), B], 1); nb = len(B); hh, ww = 1254, 500
def ve(uv, z, chon=None):
    """tra ve bong dang va chi so mau diem thang tai tung diem anh"""
    F_ = T if chon is None else T[chon]; with_ = torch.einsum('bk,fkc->fbc', B, uv[F_]).reshape(-1, 2); zz = (z[F_]@B.T).reshape(-1); x, y = with_[:, 0].round().long(), with_[:, 1].round().long(); ok = (x >= 0) & (x < ww) & (y >= 0) & (y < hh); idx = torch.nonzero(ok)[:, 0]; key = ((zz[idx]+2)*2e5).long()*(1 << 24)+idx; buf = torch.full((hh*ww,), 1 << 62, dtype=torch.long, device=dv); buf.scatter_reduce_(0, y[idx]*ww+x[idx], key, 'amin'); m = (buf < (1 << 62)); return m.reshape(hh, ww), torch.where(m, buf & ((1 << 24)-1), -1).reshape(hh, ww)
def dong(m): f = torch.nn.functional.max_pool2d; x = f(m[None, None].float(), 3, 1, 1); return (-f(-x, 3, 1, 1))[0, 0] > .5
def vien(m):
    """diem vien + phap tuyen ngoai"""
    x = m[None, None].float(); er = -torch.nn.functional.max_pool2d(-x, 3, 1, 1); b = ((x-er)[0, 0] > .5); k = torch.ones(1, 1, 9, 9, device=dv)/81; bl = torch.nn.functional.conv2d(x, k, padding=4)[0, 0]; gy, gx = torch.gradient(bl); return b, torch.stack([-gx, -gy], -1)/torch.sqrt(gx**2+gy**2+1e-9)[..., None]
def pad(m): o = np.zeros((hh, ww), bool); o[:m.shape[0], :m.shape[1]] = m; return torch.tensor(o, device=dv)
RNG = torch.Generator().manual_seed(0); MT = {}
for k in VIEW+('tay',):
    m = pad(Z['tay_trai'] if k == 'tay' else Z['m_'+k]); b, nn_ = vien(m); r = torch.arange(hh, device=dv)[:, None]; lo, hi = (405, 735) if k == 'tay' else [float(np.interp(q, Z['R_truoc'], Z['R_'+k])) for q in (285, 1050)]; b &= (r > lo) & (r < hi); p = torch.nonzero(b); giu = ((p[:, 0]//24*7919+p[:, 1]//24*104729) % 5 == 0); MT[k] = dict(m=m, p=p.flip(1).float(), n=nn_[p[:, 0], p[:, 1]], giu=giu, lo=lo, hi=hi)
print({k: (len(v['p']), int(v['giu'].sum())) for k, v in MT.items()}, flush=True); la_tay = (aw[T].mean(1) > .5) & (V[T][:, :, 0].mean(1) > 0) & (zr[T].mean(1) > 385)
def gan(a, na, b, nb_):
    """khoang cach toi diem gan nhat co cung huong vien"""
    with torch.no_grad(): i = torch.cat([(torch.cdist(p, b)+8*(1-(q@nb_.T))).argmin(1) for p, q in zip(a.split(3000), na.split(3000))])
    return torch.sqrt(((a-b[i])**2).sum(1)+1e-6), i
def so(P, k, muc):
    """muc: 'hoc' chi dung phan khong giu lai; 'thi' chi phan giu lai"""
    uv, z = chieu(P, 'trai' if k == 'tay' else k); D = MT[k]; m, ix = ve(uv.detach(), z.detach(), la_tay if k == 'tay' else None); F_ = T[la_tay] if k == 'tay' else T; m = dong(m); b, nn_ = vien(m); r = torch.arange(hh, device=dv)[:, None]; b = b & (r > D['lo']) & (r < D['hi']) & (ix >= 0); p = torch.nonzero(b); i = ix[p[:, 0], p[:, 1]]; q = (uv[F_[i//nb]]*B[i % nb][..., None]).sum(1); nq = nn_[p[:, 0], p[:, 1]]; d1, j = gan(q, nq, D['p'], D['n']); d2, _ = gan(D['p'], D['n'], q, nq); g_ = D['giu'] if muc == 'thi' else ~D['giu']; return d1[g_[j]], d2[g_], m
hub = lambda d, c=8.: torch.where(d < c, d**2/2/c, d-c/2)
def iou(m, k): r = torch.arange(hh, device=dv)[:, None]; s = (r > MT[k]['lo']) & (r < MT[k]['hi']); return float((m & MT[k]['m'] & s).sum()/((m | MT[k]['m']) & s).sum())
def cham(P):
    o = {}
    for k in MT: Pk = P['trai' if k == 'tay' else k]; a, b, m = so(Pk, k, 'thi'); a2, b2, _ = so(Pk, k, 'hoc'); d = torch.cat([a, b])*S*1e3; c = torch.cat([a2, b2])*S*1e3; q = lambda x, p: float(torch.quantile(x, p)); o[k] = dict(iou=round(iou(m, k), 4), thi_tb=round(float(d.mean()), 2), thi_95=round(q(d, .95), 2), hoc_tb=round(float(c.mean()), 2), hoc_95=round(q(c, .95), 2))
    return o
nrm = lambda P: torch.linalg.cross(P[T[:, 1]]-P[T[:, 0]], P[T[:, 2]]-P[T[:, 0]]); N0 = nrm(V)
def chay(lam, wl, ws, wp, wg, it):
    K = Kinv(lam); u = torch.zeros(n, 3, device=dv, requires_grad=True); w = {k: torch.zeros(len(khop), 3, device=dv, requires_grad=True) for k in VIEW}; tr = {k: torch.zeros(3, device=dv, requires_grad=True) for k in VIEW}; w0 = torch.zeros(len(TL), 3, device=dv, requires_grad=True); opt = torch.optim.Adam([dict(params=[u], lr=8e-4), dict(params=list(w.values())+([w0] if os.environ.get('NGON') else []), lr=6e-3), dict(params=list(tr.values()), lr=4e-4)]); lr0 = [g_['lr'] for g_ in opt.param_groups]
    dl = lambda: (K@(K@u))*vung
    for i in range(it):
        for g_, l in zip(opt.param_groups, lr0): g_['lr'] = l*(.05+.95*.5*(1+math.cos(math.pi*i/it)))
        d = dl()*min(1, i/(it*.15)); los = 0; bt, HD = tay_chung(V+d, w0)
        for k in VIEW:
            P = dang(bt, w[k], tr[k], HD)
            for kk in ((k, 'tay') if k == 'trai' else (k,)): a, b, _ = so(P, kk, 'hoc'); los = los+hub(a).mean()+hub(b).mean()
        gg = gian(V+d); los = los+wg*(gg**2).mean()*1e2+wp*2*(w0**2).mean(); ld = torch.sparse.mm(Ls, d)/dg; los = los+wl*(ld**2).sum(1).mean()*1e6+ws*((d-d[doi]*G)**2).sum(1).mean()*1e4+wp*sum((x**2).mean() for x in w.values())+.02*(d**2).sum(1).mean()*1e4+wp*.5*sum(((w[a]-w[b])**2).mean() for a, b in (('truoc', 'trai'), ('truoc', 'sau')))
        opt.zero_grad(); los.backward(); opt.step()
        if i % 250 == 0 or i == it-1: print(f'   {i} loi {float(los.detach()):.3f} lech max mm {float(d.detach().norm(dim=1).max()*1e3):.1f} | {time.time()-T0:.0f}s', flush=True)
    with torch.no_grad(): d = dl(); bt, HD = tay_chung(V+d, w0); P = {k: dang(bt, w[k], tr[k], HD) for k in VIEW}; lat = (float(((nrm(V+d)*N0).sum(1) < 0).float().mean()), float(torch.quantile(gian(V+d).abs(), .99))); return (bt-V, HD), P, {k: (w[k]*tyle).detach() for k in VIEW}, lat
with torch.no_grad(): goc = cham({k: V for k in VIEW}); print('BAN DAU', json.dumps(goc), flush=True)
r_ = np.random.default_rng(1); LAM = sorted(r_.choice([3., 10., 30.], CFG)) if CFG > 1 else [10.]; KQ, best = [], None
for c in range(CFG):
    if c and time.time()-T0 > GIAY*(1-1/CFG): break
    h = dict(lam=float(LAM[c]), wl=float(10**r_.uniform(-1.5, .5)), ws=float(10**r_.uniform(-1, .5)), wp=float(10**r_.uniform(-.7, .7)), wg=float(10**r_.uniform(-.3, 1.2))) if CFG > 1 else dict(lam=10., wl=.3, ws=1., wp=1., wg=3.)
    d, P, w, lat = chay(**h, it=IT)
    with torch.no_grad(): s = cham(P); v = [s[k]['thi_tb']+.25*s[k]['thi_95'] for k in s]; diem = sum(v)/len(v)+400*max(0, lat[0]-.001)+12*max(0, lat[1]-.25); KQ.append(dict(h=h, diem=round(diem, 3), lat=round(lat[0], 5), gian99=round(lat[1], 3), **s)); print('CAU HINH', c, json.dumps(KQ[-1]), flush=True)
    if best is None or diem < best[0]: best = (diem, d, P, w, h); np.savez_compressed(ra+'/nan.npz', d=d[0].cpu().numpy(), H=d[1].cpu().numpy(), goc=Z['goc'], **{'P_'+k: P[k].detach().cpu().numpy().astype(np.float32) for k in VIEW}, **{'w_'+k: w[k].cpu().numpy() for k in VIEW})
    json.dump(dict(ban_dau=goc, ket_qua=KQ, chon=best[4], thiet_bi=dv, giay=round(time.time()-T0)), open(ra+'/diem.json', 'w'), indent=1)
print('XONG', best[0], best[4], round(time.time()-T0), 's')
