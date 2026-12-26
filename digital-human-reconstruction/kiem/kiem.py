"""Tu doi chieu ban 3D voi anh mau: ve GLB dung goc may anh cua anh, cham diem tung vung, to ban do sai lech.
   python kiem/kiem.py viewer_dau/dau.glb viewer_nguoi/nguoi.glb ra_thu_muc"""
import sys, os, json, struct, io, contextlib; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path += [H_+'/../t1_face', H_+'/../body']
import numpy as np, cv2
with contextlib.redirect_stdout(io.StringIO()):
    from grid import zbuf, proj, PO, ref, fg, hairmask, W as TW
def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20+n]); B = b[28+n:]; o = []
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; return np.frombuffer(B, {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']], a['count']*{'VEC4': 4, 'VEC3': 3, 'VEC2': 2, 'SCALAR': 1}[a['type']], v['byteOffset']).reshape(a['count'], -1)
    for m in J['meshes']:
        q = m['primitives'][0]; P = acc(q['attributes']['POSITION']); t = J['textures'][J['materials'][q['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]; i = J['images'][t.get('source', t.get('extensions', {}).get('EXT_texture_webp', {}).get('source'))]; v = J['bufferViews'][i['bufferView']]; im = cv2.imdecode(np.frombuffer(B[v['byteOffset']:v['byteOffset']+v['byteLength']], np.uint8), -1)
        o.append(dict(n=m['name'], V=np.c_[P[:, 0], -P[:, 2], P[:, 1]].astype(float), T=acc(q['indices']).reshape(-1, 3).astype(np.int64), U=acc(q['attributes']['TEXCOORD_0']).astype(float), im=im))
    return o
def draw(parts, cam, S=(1254, 1254), bg=(236, 234, 236)):
    """cam: V -> (pixel, do sau). Lop trong suot (toc) trong tren sau cung"""
    n = max(S); C = np.full((n, n, 3), bg, float); Z = np.full((n, n), 1e8); hair = np.zeros((n, n)); lab = np.zeros((n, n), np.int8)
    for k, p in enumerate(sorted(parts, key=lambda p: 2 if p['n'] == 'soi' else p['n'] == 'toc')):
        P, d = cam(p['V']); zb, G = zbuf(P, d, p['T'], p['U'], n); m = (zb < Z); 
        if not m.any(): continue
        h, w = p['im'].shape[:2]; uv = G[m]; c = cv2.remap(p['im'], (uv[:, 0]*w-.5).astype(np.float32).reshape(-1, 1), (uv[:, 1]*h-.5).astype(np.float32).reshape(-1, 1), 1, borderMode=cv2.BORDER_WRAP if p['n'] == 'toc' else 1).reshape(len(uv), -1).astype(float) if len(uv) < 32000 else np.vstack([cv2.remap(p['im'], (q[:, 0]*w-.5).astype(np.float32).reshape(-1, 1), (q[:, 1]*h-.5).astype(np.float32).reshape(-1, 1), 1, borderMode=cv2.BORDER_WRAP if p['n'] == 'toc' else 1).reshape(len(q), -1).astype(float) for q in np.array_split(uv, len(uv)//30000+1)]); a = c[:, 3:]/255 if c.shape[1] == 4 else np.ones((len(c), 1)); a = np.where(a < (.3 if p['n'] == 'toc' else .02), 0, a) if c.shape[1] == 4 else a; C[m] = C[m]*(1-a)+c[:, :3]*a; j = np.zeros((n, n), bool); j[m] = a[:, 0] > .5; Z[j] = zb[j]; lab[j] = 2 if p['n'] in ('toc', 'bui', 'soi') else 1
    return C[:S[0], :S[1]].clip(0, 255).astype(np.uint8), lab[:S[0], :S[1]]
LAB = lambda i: cv2.cvtColor(i.astype(np.float32)/255, cv2.COLOR_BGR2LAB)
def blur(i, m, s): m = m.astype(np.float32); return cv2.GaussianBlur(i*m[..., None], (0, 0), s)/np.maximum(cv2.GaussianBlur(m, (0, 0), s), 1e-3)[..., None]
def vien(a, b):
    """khoang cach hai duong bao: trung vi, 95%"""
    e = lambda m: cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3))) > 0; da = cv2.distanceTransform((~e(a)).astype(np.uint8), 2, 5); d = da[e(b)]; return float(np.median(d)), float(np.percentile(d, 95))
def heat(d, m, top=25): h = cv2.applyColorMap((d/top*255).clip(0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO); h = 255-((255-h)*0+0) if 0 else h; o = np.full_like(h, 255); o[m] = h[m]; return o
def dau(path, out):
    parts = load(path); R = {}; sh = []
    for v in ('front', 'quarter', 'left'):
        I, L = draw(parts, lambda V: proj(V, PO[v])); r = ref[v]; F = fg(v) > 0; Lr = LAB(r); La = LAB(I); hr = (Lr[..., 0] < 42) & F; ha = (L == 2) & (La[..., 0] < 60); top = np.zeros_like(F); top[:950] = 1
        sk = (L == 1) & F & ~cv2.dilate(hr.astype(np.uint8), np.ones((25, 25))).astype(bool) & (Lr[..., 0] > 60) & top; sk = cv2.erode(sk.astype(np.uint8), np.ones((9, 9))) > 0; A, B = blur(La, sk, 10), blur(Lr, sk, 10); off = np.median((A-B)[sk], 0); d = np.linalg.norm(A-B-off, axis=2)
        band = lambda X: np.linalg.norm(blur(X, sk, 7)-blur(X, sk, 32), axis=2)[sk]; x = dict(da_lech=float(d[sk].mean()), da_loang=float(np.percentile(d[sk], 97)), do_loang_3d=float(np.percentile(band(La), 95)), do_loang_anh=float(np.percentile(band(Lr), 95)), toc_trung=float((ha & hr & top).sum()/((ha | hr) & top).sum()))
        fa = (L > 0) & top; m = vien(fa, F & top); k = PO[v][5]/1000; x.update(vien_mm=m[0]/k, vien95_mm=m[1]/k)
        if v == 'left': e = np.zeros(F.shape, np.uint8); cv2.ellipse(e, (678, 552), (72, 112), 15, 0, 360, 1, -1); e = e > 0; x['tai_lech'] = float(np.linalg.norm(cv2.GaussianBlur(La, (0, 0), 4)-cv2.GaussianBlur(Lr, (0, 0), 4), axis=2)[e].mean())
        R[v] = {a: round(b, 2) for a, b in x.items()}; al = np.linalg.norm(cv2.GaussianBlur(La, (0, 0), 6)-cv2.GaussianBlur(Lr, (0, 0), 6), axis=2); sh += [np.hstack([cv2.resize(q, (500, 500), interpolation=3) for q in (r, I, heat(al, (F | fa) & top, 40))])]
        try:
            fd = cv2.FaceDetectorYN.create(os.environ['YUNET'], '', (1254, 1254), .5); fr = cv2.FaceRecognizerSF.create(os.environ['SFACE'], ''); ft = [fr.feature(fr.alignCrop(q, fd.detect(q)[1][0])) for q in (r, I)]; R[v]['nhan_dang'] = round(float(fr.match(*ft, 0)), 3)
        except Exception: pass
    cv2.imwrite(out+'/dau.png', np.vstack(sh)); return R
def nguoi(path, out):
    from than import MK, IMG, CX, X0, SX, S as s, z2r, r2z, FLOOR
    parts = load(path); R = {}; sh = []; yy, xx = np.mgrid[0:1254, 0:432].astype(np.float32)
    for v in ('truoc', 'trai', 'sau'):
        w = MK[v].shape[1]; cx = dict(truoc=CX['truoc'], sau=CX['sau']-823, trai=SX-491)[v]; f = dict(truoc=lambda V: (V[:, 0], V[:, 1]), sau=lambda V: (-V[:, 0], -V[:, 1]), trai=lambda V: (V[:, 1], -V[:, 0]))[v]; I, L = draw(parts, lambda V: (np.c_[f(V)[0]/s+cx, z2r(V[:, 2], v)], f(V)[1]), (1254, w)); r = IMG[:, X0[v]:X0[v]+w]; F = MK[v]; bodyr = np.zeros_like(F); bodyr[255:1185] = 1; A = (L > 0) & bodyr; B = F & bodyr; m = vien(A, B); c = cv2.erode((A & B).astype(np.uint8), np.ones((5, 5))) > 0; d = np.linalg.norm(blur(LAB(I), c, 3)-blur(LAB(r), c, 3), axis=2); x = dict(trung=float((A & B).sum()/(A | B).sum()), vien_mm=m[0]*s*1e3, vien95_mm=m[1]*s*1e3, mau_lech=float(d[c].mean()))
        if v == 'trai':                                                    # do tron cua mong: ban kinh cong tai diem nho nhat, 3D so voi anh
            def cong(M): e = np.array([np.flatnonzero(M[i]).max() for i in range(560, 680)], float); e = np.convolve(e, np.ones(9)/9, 'valid'); i = int(np.clip(e.argmax(), 28, len(e)-29)); q = np.polyfit(np.arange(-28, 29), e[i-28:i+29], 2); return float(abs(1/(2*q[0]))*s*1e3)
            x['mong_ban_kinh_3d_mm'], x['mong_ban_kinh_anh_mm'] = cong(L > 0), cong(F)
        R[v] = {a: round(b, 3) for a, b in x.items()}; sh += [r, I, heat(d, c)]
    cv2.imwrite(out+'/nguoi.png', np.hstack(sh)); return R
NG = dict(da_loang=9, tai_lech=9, vien95_mm=6, toc_trung=(.85, 1), nhan_dang=(.55, 1), mau_lech=6, trung=(.93, 1))
if __name__ == '__main__':
    out = sys.argv[3]; os.makedirs(out, exist_ok=True); R = {}
    if sys.argv[1] != '-': R['dau'] = dau(sys.argv[1], out)
    if sys.argv[2] != '-': R['nguoi'] = nguoi(sys.argv[2], out)
    json.dump(R, open(out+'/diem.json', 'w'), indent=1); bad = 0
    for a in R:
        for v, x in R[a].items():
            print(a, v, ' '.join(f"{k}={y}{'' if k not in NG else ' OK' if (NG[k][0] <= y if isinstance(NG[k], tuple) else y <= NG[k]) else ' [CHUA DAT]'}" for k, y in x.items())); bad += sum(k in NG and not (NG[k][0] <= y if isinstance(NG[k], tuple) else y <= NG[k]) for k, y in x.items())
    print('so muc chua dat:', bad)
