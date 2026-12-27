"""Gom luoi da dau, goc may anh, anh mau va mat na da thanh mot tep cho chinh.py.  $PY chinh_anh/goi_du_lieu.py ra.npz   (chay skin.py, bake.py truoc)"""
import sys, os; os.environ['KHONG_CHINH'] = '1'; sys.path.insert(0, 't1_face')
from grid_render import *
from skin import BROW
EL = lambda s, d: cv2.dilate(s, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d)))
def hull(g, d): t = np.zeros((1254, 1254), np.uint8); cv2.fillConvexPoly(t, cv2.convexHull(g.astype(np.int32)), 1); return EL(t, d)
def da(v):
    """da that su nhin thay: bo toc, soi toc roi, ao, day chuyen, nen"""
    im = ref[v]; L, A, B = [c.astype(np.float32) for c in cv2.split(cv2.cvtColor(im, cv2.COLOR_BGR2LAB))]; net = np.zeros((1254, 1254), np.uint8)
    if v == 'left': cv2.ellipse(net, (678, 552), (60, 96), 15, 0, 360, 1, -1); net |= hull(np.array([[455, 455], [540, 455], [540, 520], [455, 520]]), 1)
    else:
        lm = RL if v == 'front' else RQ
        for g, d in ((EYEI[:16], 25), (EYEI[16:], 25), (BROW[0], 13), (BROW[1], 13), (np.array([98, 327, 2, 129, 358]), 21), (np.array([61, 291, 0, 17, 40, 270, 91, 321]), 21)): net |= hull(lm[g], d)
        net |= hull(lm[np.array([133, 362, 61, 291, 50, 280, 9])], 25)                 # giua mat: khong co soi toc roi
        if v == 'front': cv2.circle(net, (776, 596), 12, 1, -1)                        # not ruoi: chi lay o anh truoc
    g = cv2.GaussianBlur(L, (0, 0), 1); soi = (cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((25, 25))) - g > 7).astype(np.uint8) & (1-net); toi = (cv2.GaussianBlur(L, (0, 0), 2) < 140).astype(np.uint8) & (1-net); toi = cv2.morphologyEx(toi, cv2.MORPH_OPEN, np.ones((3, 3)))
    ao = cv2.morphologyEx(((B < 130) & (L > 120) & (net == 0)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7))); f = cv2.erode(fg(v).astype(np.uint8), np.ones((7, 7)))
    m = f & (1-EL(soi, 7)) & (1-EL(toi, 13)) & (1-EL(ao, 15)); v == 'front' or cv2.circle(m, dict(quarter=(664, 607), left=(381, 604))[v], 14, 0, -1); n, lb, st, _ = cv2.connectedComponentsWithStats(m); return m*(np.r_[0, st[1:, 4] > 1500][lb] > 0)
if __name__ == '__main__':
    tri = lambda F: np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); T_ = tri(FV); U_ = VT[tri(FT)]-np.r_[FM, FM][:, None, None]*[1, 0]; M_ = np.r_[FM, FM]
    o = dict(X=X, T=T_, U=U_.astype(np.float32), M=M_, C0=C0, DIST=DIST, N=vnorm(X, T_)); sh = []
    out = (o['N']*(X-X.mean(0))).sum(1).mean(); o['N'] *= np.sign(out)
    lid = np.abs(X[:, 0])
    for v in PO:
        m = da(v); F = fg(v).astype(np.uint8); h = EL((cv2.cvtColor(ref[v], cv2.COLOR_BGR2LAB)[..., 0] < 110).astype(np.uint8), 31); o |= {f'po_{v}': PO[v], f'im_{v}': cv2.imencode('.jpg', ref[v], [1, 96])[1], f'da_{v}': np.packbits(m), f'fg_{v}': np.packbits(F), f'toc_{v}': np.packbits(h), f'off_{v}': cv2.resize(SRC[[s['v'] for s in SRC].index(v)]['off'], (64, 64), interpolation=cv2.INTER_AREA)}; sh.append(cv2.resize((ref[v]*(.25+.75*m[..., None])).astype(np.uint8), (600, 600)))
    for k in ('mat', 'gay'): o['tex_'+k] = cv2.imencode('.jpg', cv2.imread(f'{W}/bk_{k}.png'), [1, 96])[1]
    # dinh duoc phep dich: khong dung mi mat, moi, lo mui, tai, day co (de con khop cau mat, rang, than)
    P = proj(X, PO['front'])[0]; d = np.full(len(X), 1e9)
    for g, r in ((EYEI[:16], 24), (EYEI[16:], 24), (np.array([61, 291, 0, 17, 40, 270, 91, 321]), 12), (np.array([98, 327, 2]), 6)): c = cv2.distanceTransform(1-hull(RL[g], r), 2, 5); d = np.minimum(d, remap(c, P[:, 0], P[:, 1], 1, 999))
    s_ = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); _, e = earset(); o['cho'] = np.where(X[:, 1] < .0, s_(0, 45, d), 1)*np.where(np.abs(X[:, 0]) > .05, s_(1.0, 1.7, e), 1)*s_(X[:, 2].min()+.01, X[:, 2].min()+.05, X[:, 2]); print('X', X.min(0).round(3), X.max(0).round(3), 'cho>0.5:', (o['cho'] > .5).mean().round(2))
    np.savez_compressed(sys.argv[1], **o); cv2.imwrite(W+'/da.png', np.hstack(sh)); print(os.path.getsize(sys.argv[1])/1e6, 'MB')
