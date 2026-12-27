"""Nhan cau quay duoc: long trang va trong den tron du (khong in da, mi, dom sang) + lop bong dung yen (bong mi, dom sang, khoe mat).
Goi tu bake.py. Toa do bang mau: chieu thang tu phia truoc, u = x, v = z quanh tam cau, nua be rong RT met."""
import numpy as np, cv2, mat_mieng
RT, S = .0178, 720
s_ = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def loang(im, w, n=8):
    """lap cho thieu bang trung binh co trong so tu min den tho"""
    ims, ws = [im*w[..., None]], [w]
    for _ in range(n):
        if min(ims[-1].shape[:2]) < 4: break
        ims.append(cv2.pyrDown(ims[-1])); ws.append(cv2.pyrDown(ws[-1]))
    o = ims[-1]/np.maximum(ws[-1], 1e-6)[..., None]
    for a, b in zip(ims[-2::-1], ws[-2::-1]): u = cv2.pyrUp(o, dstsize=a.shape[1::-1]); t = np.clip(b, 0, 1)[..., None]; o = a/np.maximum(b, 1e-4)[..., None]*t+u*(1-t)
    return o
def tao(X, F, V, T, Nn, e, idx, bake):
    """-> phan nhan cau, phan lop bong (ten, dinh, phap tuyen, tam giac, uv, anh BGR, alpha), tam cau"""
    c = mat_mieng.cau(X, idx); sg = np.sign(c[0]); P = V-c; uv = np.c_[P[:, 0]/RT, P[:, 2]/RT]*.5+.5; tr = T[(P[T][:, :, 1].mean(1) < .002)]; P2 = P*[1.01, 1.012, 1.01]; ben = P[:, 0]*sg < 0; P2[ben, 0] *= 1.16; uv2 = np.c_[P2[:, 0]/RT, P2[:, 2]/RT]*.5+.5; im, _, pos, m = bake(uv2[tr], tr, S, False, c+P2)      # lop bong rong hon o phia khoe trong de kin khe; im = im.astype(np.float32)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); mm = 2*RT*1e3/S; x, z = ((xx+.5)/S*2-1)*RT*1e3, (1-(yy+.5)/S*2)*RT*1e3     # mm quanh tam cau
    d = mat_mieng.vong(F, len(X))['trai' if sg > 0 else 'phai']; r = np.where(d == 0)[0]; q = X[r]-c; a = np.argsort(np.arctan2(q[:, 2]-q[:, 2].mean(), q[:, 0]-q[:, 0].mean())); q = q[a]*1e3; pg = np.c_[(q[:, 0]/(RT*1e3)*.5+.5)*S-.5, (.5-q[:, 2]/(RT*1e3)*.5)*S-.5]
    ho = np.zeros((S, S), np.uint8); cv2.fillPoly(ho, [pg.round().astype(np.int32)], 1); sau = cv2.distanceTransform(ho, cv2.DIST_L2, 5)*mm      # mm tinh tu mep mi vao trong
    g = cv2.GaussianBlur(cv2.cvtColor(im.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 3); th = np.linspace(-np.pi, np.pi, 180, endpoint=False); best = (-1, 0, 0, 6)
    lay = lambda A, cx, cz, R: cv2.remap(A, ((cx+R*np.cos(th))/(RT*1e3)*.5*S+S/2-.5).astype(np.float32)[None], (S/2-.5-(cz+R*np.sin(th))/(RT*1e3)*.5*S).astype(np.float32)[None], 1)[0]
    x0 = float((x*(g < 85)*(sau > 1.2)).sum()/np.maximum(((g < 85)*(sau > 1.2)).sum(), 1)); z0 = float((z*(g < 85)*(sau > 1.2)).sum()/np.maximum(((g < 85)*(sau > 1.2)).sum(), 1))
    for R in np.arange(4.8, 7.4, .15):
        for cx in x0+np.arange(-1.2, 1.21, .2):
            for cz in z0+np.arange(-1.5, 1.6, .25):
                ok = lay(sau, cx, cz, R+.4) > .7
                if ok.sum() < 40: continue
                k = (np.clip(lay(g, cx, cz, R+.5)-lay(g, cx, cz, R-.5), 0, 60)*ok).sum()/ok.sum()
                if k > best[0]: best = (k, cx, cz, R)
    _, cx, cz, R = best; rr = np.hypot(x-cx, z-cz)/R; fi = np.arctan2(z-cz, x-cx); print(f'nhan cau {"trai" if sg > 0 else "phai"}: tam den lech ({cx:.2f}, {cz:.2f}) mm, ban kinh {R:.2f} mm, ro {best[0]:.0f}')
    # trong den: trai theo cuc, cho bi mi che hoac dom sang thi lay tu cho doi xung con lai
    nr, nt = 128, 512; Rr, Tt = np.meshgrid(np.linspace(0, 1.12, nr), np.linspace(-np.pi, np.pi, nt, endpoint=False), indexing='ij'); mx = ((cx+R*Rr*np.cos(Tt))/(RT*1e3)*.5*S+S/2-.5).astype(np.float32); my = (S/2-.5-(cz+R*Rr*np.sin(Tt))/(RT*1e3)*.5*S).astype(np.float32); po = cv2.remap(im, mx, my, cv2.INTER_CUBIC); ps = cv2.remap(sau, mx, my, 1); L = po.mean(2)
    duoi = np.sin(Tt) < .15; tb = np.array([np.median(L[i][(ps[i] > .9) & duoi[i]]) for i in range(nr)]); sang = cv2.dilate(((L > tb[:, None]+22) & (Rr < .86)).astype(np.uint8), np.ones((9, 25))).astype(np.float32); w = s_(.9, 2., ps)*(1-sang)*s_(.25, -.1, np.sin(Tt)); w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 2)
    guong = lambda A: np.roll(A[:, ::-1], 1, 1); w2 = guong(w)*s_(-.1, .25, np.sin(Tt)); A = np.concatenate([(po*w[..., None]+guong(po)*w2[..., None])/np.maximum(w+w2, 1e-3)[..., None]]*3, 1).astype(np.float32); pd = loang(A, np.concatenate([(w+w2)]*3, 1).clip(0, 1).astype(np.float32))[:, nt:2*nt]   # nua tren (mi che) lay guong nua duoi
    dt = s_(.39, .30, Rr)[..., None]; pd = pd*(1-dt)+np.minimum(pd, [30, 24, 24])*dt
    den_ = cv2.remap(np.hstack([pd, pd[:, :1]]).astype(np.float32), ((fi+np.pi)/(2*np.pi)*nt).astype(np.float32), (np.minimum(rr, 1.1)/1.12*(nr-1)).astype(np.float32), 1)
    # long trang: mau trung vi cho sang, giu van min o cho nhin thay, toi dan ra khoe
    wt = s_(1., 2., sau)*s_(1.12, 1.22, rr); v = im[wt > .8]; mau = np.median(v[v.mean(1) > np.percentile(v.mean(1), 86)], 0)*1.04; tr0 = np.ones((S, S, 3), np.float32)*mau; mo = cv2.GaussianBlur(im, (0, 0), 2)-cv2.GaussianBlur(im, (0, 0), 14); tr0 += np.clip(mo, -14, 14)*(cv2.GaussianBlur((wt > .9).astype(np.float32), (0, 0), 4)*.6)[..., None]
    xa = np.hypot(x-cx, z-cz)/11.5; tr0 *= (1-.14*s_(.8, 1.3, xa))[..., None]*np.array([1, 1, 1])-(.05*s_(.7, 1.2, xa))[..., None]*np.array([1, 1, 0]); a = s_(1.075, .955, rr)[..., None]; cau = tr0*(1-a)+den_*a
    # lop bong: phan toi hon nhan cau tro thanh den trong suot, dom sang thanh trang, khoe mat giu nguyen anh
    L0, L1 = cv2.GaussianBlur(cau.mean(2), (0, 0), 5), cv2.GaussianBlur(im.mean(2), (0, 0), 5); wb = s_(.5, 1.6, sau)*(1-s_(.88, .95, rr)*s_(1.2, 1.1, rr)); toi = np.clip(1-L1/np.maximum(L0, 1), 0, .8); toi = np.where(rr < .95, np.minimum(toi, .45), toi); toi = loang(np.repeat(toi[..., None], 3, 2).astype(np.float32), wb.astype(np.float32))[..., 0]
    tren = s_(-1.5, 1.5, z-np.interp(x, [-13, 13], [q[:, 2].min()]*2)-3); toi = np.maximum(toi*s_(3.4, .6, sau)*1., .62*s_(1.7, -.3, sau)*tren)
    hl = np.clip((im.mean(2)-np.interp(rr, np.linspace(0, 1.12, nr), tb)-22)/150, 0, 1)*(rr < .84)*s_(1., 1.8, sau); hl = cv2.GaussianBlur(hl.astype(np.float32), (0, 0), .8)
    kx = (x-(q[:, 0].min() if sg > 0 else q[:, 0].max()))*sg; kh = np.maximum(s_(3.6, 1.8, kx), 0)*s_(1.15, 1.35, rr); kn = ((q[:, 0].max() if sg > 0 else q[:, 0].min())-x)*sg; kh = np.maximum(kh, s_(1.8, .6, kn)*s_(1.15, 1.35, rr))
    aa = 1-(1-toi)*(1-hl); bg = np.where((hl > .02)[..., None], np.array([255, 252, 250])*(hl/np.maximum(aa, 1e-3))[..., None], [18, 16, 22]); bg = np.where((hl > .02)[..., None], np.clip(bg, 0, 255), bg); al = aa*(1-kh)+kh; bg = (bg*(aa*(1-kh))[..., None]+im*kh[..., None])/np.maximum(al, 1e-3)[..., None]; bg = np.where((al > .01)[..., None], bg, [18, 16, 22])
    n = P/mat_mieng.CAU**2; n /= np.linalg.norm(n, axis=1)[:, None]; V2 = c+P2
    return (f'mat_cau{e}', V, n, T, uv[T], cau.clip(0, 255), None), (f'mat_bong{e}', V2, n, tr, uv2[tr], bg.clip(0, 255), al.clip(0, 1))
