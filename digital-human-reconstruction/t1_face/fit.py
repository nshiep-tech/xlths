"""T1: khop khoi mat MPFB2 theo anh chinh dien + anh nghieng. Khong toc, khong chieu anh len mat."""
import sys, os, json, numpy as np, cv2, bpy, math, time
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from scipy.spatial import cKDTree
W = os.environ['T1_WORK']; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE+'/out/'
BASE = os.environ.get('BASE', 'ict'); z = np.load(f'{W}/{BASE}.npz'); B, F = z['B'], z['F']; N = [str(n) for n in z['N']]; D = z['D']
body, eL, eR = z['g_body'], z['g_helper-l-eye'], z['g_helper-r-eye']; keep = body | eL | eR
top = B[body, 2].max(); C0 = np.array([0, -.05, top-.11])
if BASE == 'ict': C0 = np.array([0, -.05, 0.])
Fh = F[keep[F].all(1) & (B[F][:, :, 2].mean(1) > top-.30)]; TRI = np.vstack([Fh[:, [0, 1, 2]], Fh[:, [0, 2, 3]]])
isbody = body[TRI].all(1)
# gop trai/phai thanh mot thong so doi xung
g = {}
for i, n in enumerate(N):
    k = n.replace('/r-', '/l-'); g.setdefault(k, []).append(i)
names = [k for k in g if not any(s in k for s in ('neck-back', 'cleft'))]
DS = np.stack([D[g[k]].sum(0) for k in names]); act = np.abs(DS[:, TRI.ravel()]).max((1, 2)) > 1e-6
names = [n for n, a in zip(names, act) if a]; DS = DS[act].astype(float); nw = len(names)
ears = z['g_ears'] if 'g_ears' in z else np.abs(DS[[i for i, n in enumerate(names) if n.startswith('ears/')]]).max((0, 2)) > 1e-4; ears &= body & (B[:, 0] > 0)
SZ = 1254.
def proj(X, p):                                  # p = rotvec(3) tx ty scale ; dist co dinh
    R = Ro.from_rotvec(p[:3]).as_matrix(); Y = (X-C0) @ R.T   # Y: x phai, y vao trong, z len
    q = p[5]*DIST/(DIST+Y[:, 1]); return np.stack([p[3]+q*Y[:, 0], p[4]-q*Y[:, 2]], 1), Y[:, 1]
DIST = float(os.environ.get('DIST', 1.4))
det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=os.environ['FLM']), min_face_detection_confidence=.2))
def lms(img):
    r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB).copy()))
    return np.array([[q.x*img.shape[1], q.y*img.shape[0]] for q in r.face_landmarks[0]])*(SZ/img.shape[0]) if r.face_landmarks else None
# ---------- render
def gaze(X, c, rad, side):
    if PF is None: return (math.pi/2, 0, 0)
    t = RL[473 if side == 0 else 468]; P = proj(c[None]+[[0, -rad, 0]], PF)[0][0]; k = PF[5]*rad; a, b = np.clip((t-P)/k, -.35, .35)
    return (math.pi/2+math.asin(b), 0, math.asin(a))
def mesh(name, X, faces, mats, fm):
    m = bpy.data.meshes.new(name); u, inv = np.unique(faces, return_inverse=True); m.from_pydata(X[u].tolist(), [], [f if f[2] != f[3] else f[:3] for f in inv.reshape(faces.shape).tolist()])
    for c in mats: m.materials.append(c)
    m.polygons.foreach_set('material_index', fm); m.polygons.foreach_set('use_smooth', [True]*len(faces)); m.update()
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
def mat(n, c, r=.55):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
LIPO = [61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185]
BROW = [[70,63,105,66,107,55,65,52,53,46], [300,293,334,296,336,285,295,282,283,276]]
LID = [[33,246,161,160,159,158,157,173,133], [263,466,388,387,386,385,384,398,362]]
def paint(LF, path):
    """mau phang ve theo moc cua CHINH mo hinh; khong lay diem anh nao tu anh mau"""
    S = 4; T = np.full((1254*S//2, 1254*S//2, 3), (196, 208, 236), np.float32); q = lambda i: (LF[i]*S/2).astype(np.int32)
    def lay(draw, col, blur, a):
        m = np.zeros(T.shape[:2], np.float32); draw(m); m = cv2.GaussianBlur(m, (0, 0), blur)[..., None]*a; T[:] = T*(1-m)+np.array(col, np.float32)*m
    for c in (50, 280): lay(lambda m: cv2.circle(m, tuple(int(v) for v in q([c])[0]), 95, 1, -1), (188, 184, 240), 50, .35)
    lay(lambda m: cv2.fillPoly(m, [q(LIPO)], 1), (98, 92, 205), 5, .9)
    for b in BROW:
        u, l = q(b[:5]).astype(float), q(b[5:][::-1]).astype(float); c = u*.45+l*.55; th = np.linalg.norm(u-l, axis=1); c = np.stack([np.interp(np.linspace(0, 4, 60), range(5), c[:, i]) for i in (0, 1)], 1); th = np.interp(np.linspace(0, 4, 60), range(5), [.25, .5, .62, .66, .6])*th.mean()
        lay(lambda m: [cv2.circle(m, (int(a[0]), int(a[1])), max(2, int(h/2)), 1, -1) for a, h in zip(c, th)], (78, 84, 104), 9, .72)
    for b in LID: lay(lambda m: cv2.polylines(m, [q(b)], False, 1, 13), (30, 32, 42), 2, .95)
    cv2.imwrite(path, T)
def render(X, p, path, res=627, spp=24, sub=1, color=False, LF=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = spp >= 16
    s.render.resolution_x = s.render.resolution_y = res; s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .5, .52, 1)
    skin = mat('skin', (.72, .55, .48) if color else (.6, .6, .6)); lip = mat('lip', (.62, .17, .17) if color else (.6, .6, .6), .4)
    white = mat('white', (.8, .8, .8), .2); iris = mat('iris', (.035, .02, .015), .1)
    lipg = LIPS[Fh].all(1); o = mesh('b', X, Fh[body[Fh].all(1)], [skin, lip], lipg[body[Fh].all(1)].astype(int))
    if color and LF is not None:
        paint(LF, W+'/paint.png'); uv = o.data.uv_layers.new(name='p'); li = np.empty(len(o.data.loops), int); o.data.loops.foreach_get('vertex_index', li)
        co = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', co); Pp = proj(co.reshape(-1, 3), PF)[0][li]; uv.data.foreach_set('uv', np.stack([Pp[:, 0]/SZ, 1-Pp[:, 1]/SZ], 1).ravel())
        t = skin.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(W+'/paint.png', check_existing=False); t.extension = 'EXTEND'; skin.node_tree.links.new(t.outputs[0], skin.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = sub
    for e in (eL, eR):                            # cau mat tron thay the luoi phu tro
        P = X[e]; c = (P.max(0)+P.min(0))/2; rad = (P[:, 0].max()-P[:, 0].min())/2*(1.045 if BASE == 'ict' else 1)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=rad, location=c, rotation=gaze(X, c, rad, 0 if e is eL else 1)); q = bpy.context.object
        q.data.materials.append(white); q.data.materials.append(iris)
        for f in q.data.polygons: f.use_smooth = True; f.material_index = int(f.center.z > rad*.90)
    L = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); L.data.energy = 9; L.data.size = 1.2; s.collection.objects.link(L)
    R = Ro.from_rotvec(p[:3]).as_matrix(); cw = C0 + R.T @ np.array([0, -DIST, 0])
    from mathutils import Matrix, Vector
    L.location = Vector(C0 + R.T @ np.array([-.5, -1., .7])); L.rotation_euler = (Vector(C0)-L.location).to_track_quat('-Z', 'Y').to_euler()
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.sensor_width = 36
    c.data.lens = 36*p[5]*DIST/SZ; c.data.clip_start = .01
    ax = np.stack([R.T @ np.array([1, 0, 0]), R.T @ np.array([0, 0, 1]), R.T @ np.array([0, -1, 0])], 1); M = np.eye(4); M[:3, :3] = ax; M[:3, 3] = cw; c.matrix_world = Matrix(M.tolist())
    c.data.shift_x = -(p[3]-SZ/2)/SZ; c.data.shift_y = (p[4]-SZ/2)/SZ
    s.render.filepath = path; bpy.ops.render.render(write_still=True); return cv2.imread(path)
# vung moi: tinh tu cac target mieng (nhom 'lips' cua MPFB khong bao het moi)
PF = None; YAW = float(os.environ.get('YAW', 86))
LIPS = np.zeros(len(B), bool)
if os.path.exists(W+'/lips.npy'): LIPS = np.load(W+'/lips.npy')
# ---------- tuong ung diem
def hit(uv, X, p, only=None):
    """tam giac gan may anh nhat duoi moi diem 2D -> (dinh, trong so)"""
    P, d = proj(X, p); T = TRI if only is None else TRI[only]; a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; zc = d[T]
    den = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1]); den = np.where(np.abs(den) < 1e-9, 1e-9, den)
    V, Wt = [], []; near = np.unique(T); kt = cKDTree(P[near])
    for u in uv:
        l1 = ((b[:, 0]-u[0])*(c[:, 1]-u[1])-(c[:, 0]-u[0])*(b[:, 1]-u[1]))/den; l2 = ((c[:, 0]-u[0])*(a[:, 1]-u[1])-(a[:, 0]-u[0])*(c[:, 1]-u[1]))/den; l3 = 1-l1-l2
        ok = np.where((l1 >= 0) & (l2 >= 0) & (l3 >= 0))[0]
        if len(ok): i = ok[np.argmin((zc[ok]*np.stack([l1, l2, l3], 1)[ok]).sum(1))]; V.append(T[i]); Wt.append([l1[i], l2[i], l3[i]])
        else: j = near[kt.query(u, 6)[1]]; j = j[np.argmin(d[j])]; V.append([j]*3); Wt.append([1, 0, 0])
    return np.array(V), np.array(Wt, float)
E3 = np.vstack([Fh[:, [i, (i+1) % 4]] for i in range(4)]); E3 = np.unique(np.sort(E3[body[E3].all(1)], 1), axis=0)
SA = np.linspace(0, 1, 5)[:-1]
def contour(X, p):
    """duong vien truoc mat tren anh nghieng: x nho nhat theo tung hang"""
    P, _ = proj(X, p); V = np.repeat(E3, 4, 0); t = np.tile(SA, len(E3)); Q = P[V[:, 0]]*(1-t[:, None])+P[V[:, 1]]*t[:, None]
    H = {}; r = np.round(Q[:, 1]/4).astype(int); o = np.lexsort((Q[:, 0], r)); r = r[o]; f = np.r_[True, r[1:] != r[:-1]]; i = o[f]
    return Q[i], V[i], t[i]
def keys(C):
    """cac diem moc theo thu tu tu tren xuong: song mui, dinh mui, chan mui, moi tren, khe mieng, moi duoi, ranh cam, cam"""
    x, y = C[:, 0], C[:, 1]; yy = np.arange(y.min(), y.max(), 1.); xx = np.interp(yy, y, x); xx = cv2.GaussianBlur(xx[:, None], (1, 9), 0)[:, 0]
    return yy, xx
def seqkeys(C, y0, y1):
    yy, xx = keys(C); m = (yy > y0) & (yy < y1); yy, xx = yy[m], xx[m]; n = np.argmin(xx); out = [(xx[n], yy[n])]; i = n; sg = 1
    for s, lim in ((1, 70), (-1, 60), (1, 40), (-1, 50), (1, 60), (-1, 110)):
        seg = xx[i+3:i+3+lim]*s
        k = next((j for j in range(3, len(seg)-3) if seg[j] >= seg[max(0, j-12):j+13].max()), None)
        if k is None: k = int(np.argmax(seg)) if len(seg) else 0
        i = min(i+3+k, len(xx)-1); out.append((xx[i], yy[i]))
    return np.array(out)
ref = {k: cv2.imread(f'{HERE}/ref/{k}.png') for k in ('front', 'left', 'quarter')}
def refcontour():
    im = cv2.GaussianBlur(cv2.cvtColor(ref['left'], cv2.COLOR_BGR2LAB).astype(np.float32), (3, 3), 0); C = []
    for y in range(350, 846, 2):
        bg = im[y, 10:150].mean(0); d = np.linalg.norm(im[y]-bg, axis=1) > 14; r = np.where(d & np.roll(d, -1) & np.roll(d, -3) & np.roll(d, -6))[0]; r = r[(r > 180) & (r < 640)]
        if len(r) and not 395 < y < 520: C.append((r[0], y))
    return np.array(C, float)
RC = refcontour(); RC[RC[:, 1] < 395, 0] = 282; RK = seqkeys(RC, 540, 836); RL = lms(ref['front']); RQ = lms(ref['quarter'])
def menton(C, ychin):
    """day cam: hang dau tien duoi cam ma vien lui nhanh ra sau"""
    yy, xx = keys(C); j = np.where((yy > ychin-25) & (np.gradient(xx) > 3))[0]; j = j[0] if len(j) else len(yy)-1; return xx[j], yy[j]
RM = menton(RC, 800); FIXC = None; RCD = np.stack([np.interp(np.arange(350, RM[1], .5), RC[:, 1], RC[:, 0]), np.arange(350, RM[1], .5)], 1); print('day cam anh', RM)
OVAL = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
FOREH = [10,338,297,332,284,251,389,162,21,54,103,67,109,127,356]  # bi toc che
wl = np.ones(478); wl[OVAL] = .6; wl[FOREH] = .1
EYEI = [33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7,263,466,388,387,386,385,384,398,362,382,381,380,374,373,390,249]
LIPI = [61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185,13,14]; NOSI = [1,2,98,327,129,358,64,294,48,278,4,5,45,275,49,279,115,344]
wl[EYEI] = 2.6; wl[LIPI] = 2.; wl[NOSI] = 2.
wq = wl.copy(); wq[OVAL] = 1.2; wq[[251, 389, 356, 454, 284]] = .1
IOD = np.linalg.norm(RL[33]-RL[263])
PROF = {263: (373, 485), 291: (340, 710)}         # khoe mat, khoe mieng nhin tu ben
EARP = dict(top=(692, 462), bottom=(640, 650), back=(741, 520))
def earpts(X, p):
    P, _ = proj(X, p); i = np.where(ears)[0]; Q = P[i]; return dict(top=i[Q[:, 1].argmin()], bottom=i[Q[:, 1].argmax()], back=i[Q[:, 0].argmax()])
def initpose():
    a = np.array([0, 0, 0, 627, 560, 3000.]); b = np.array([*Ro.from_euler('z', -86, degrees=True).as_rotvec(), 520, 560, 3000.])
    return a, b
REG = np.array([45. if n.startswith(('head/', 'forehead/', 'neck/')) else 12. if n.startswith(('m_', 'ears/')) else 3.5 for n in names])
LO, HI = np.zeros(nw), np.ones(nw)
if BASE == 'ict': REG = np.full(nw, float(os.environ.get('RID', 9))); LO, HI = np.full(nw, -3.), np.full(nw, 3.)
FREE = ((.02, .016, 30.), (.009, .0085, 28.), (.0045, .0045, 26.))
LAND = None
def addfree(X, LF, pf):
    """them co so nan mem: buou Gauss doi xung quanh cac diem mat (chi tren da, khong dung cau mat)"""
    global DS, nw, REG, LO, HI, names
    V, Wt = hit(LF, X, pf); Q = (X[V]*Wt[..., None]).sum(1); Q = Q[[i for i in range(468) if i not in FOREH]]; Q[:, 0] = np.abs(Q[:, 0]); ex = []
    for sig, sp, rg in FREE if BASE == 'ict' else ((.022, .016, 9.), (.009, .0085, 9.), (.0045, .0045, 10.)):
        c = [Q[0]]
        fine = Q if sig > .005 else Q[(np.abs(np.linalg.norm(Q-(X[eL].mean(0)+[0, -.01, 0]), axis=1)) < .026)]
        c = [fine[0]]
        while True:
            d = np.min([np.linalg.norm(fine-k, axis=1) for k in c], 0)
            if d.max() < sp: break
            c.append(fine[d.argmax()])
        for k in c:
            km = k*[-1, 1, 1]; a = np.exp(-((X-k)**2).sum(1)/2/sig**2); b = np.exp(-((X-km)**2).sum(1)/2/sig**2); a[eL | eR] = 0; b[eL | eR] = 0; amp = min(.005, sig*.5)
            for ax in range(3):
                e = np.zeros_like(X)
                if ax == 0:
                    if k[0] < .002: continue
                    e[:, 0] = (a-b)*amp
                else: e[:, ax] = np.maximum(a, b)*amp if k[0] < .002 else (a+b)*amp
                ex.append(e); REG = np.append(REG, rg); LO = np.append(LO, -3.); HI = np.append(HI, 3.); names.append(f'free{sig}')
    DS = np.concatenate([DS, np.array(ex)]); nw = len(DS)
def shape(w):
    X = B + np.tensordot(w, DS, 1)
    for e in (eL, eR):                            # mi mat khong duoc chui vao cau mat
        P = X[e]; c = (P.max(0)+P.min(0))/2; rad = (P[:, 0].max()-P[:, 0].min())/2*(1.05 if BASE == 'ict' else 1.03); v = X-c; d = np.linalg.norm(v, axis=1); m = body & (d < rad) & (v[:, 1] < -rad*.25)
        X[m] = c+v[m]/d[m, None]*rad
    return X
def solve(X, w, pf, pl, LF, free=True, pq=None, LQ=None):
    """mot vong Gauss-Newton: LF = moc MediaPipe do tren ban render hien tai (khu sai lech cua bo do)"""
    global FIXC, SUB
    V1, W1 = hit(LF, X, pf); V5, W5 = hit(LQ, X, pq)
    if FIXC is None or not free:                  # moc duong nghieng gan CO DINH len luoi, tinh mot lan tren mat trung binh
        C, CV, Ct = contour(X, pl); mk = np.vstack([seqkeys(C, *NOSEWIN(X, pl)), [menton(C, NOSEWIN(X, pl)[1])]]); rk = np.vstack([RK, [RM]]); ti, tgt, wt = [], [], []
        for a in range(len(mk)-1):
            for f in np.linspace(0, 1, 7)[:-1] if a < len(mk)-2 else np.linspace(0, 1, 9):
                y = mk[a, 1]*(1-f)+mk[a+1, 1]*f; yr = rk[a, 1]*(1-f)+rk[a+1, 1]*f; ti.append(np.abs(C[:, 1]-y).argmin()); tgt.append((np.interp(yr, RC[:, 1], RC[:, 0]), yr)); wt.append(1.)
        for dy in np.r_[10:78:8, 200:241:10]: ti.append(np.abs(C[:, 1]-(mk[0, 1]-dy)).argmin()); tgt.append((np.interp(RK[0, 1]-dy, RC[:, 1], RC[:, 0]), RK[0, 1]-dy)); wt.append(.7)
        ti = np.array(ti); FIXC = CV[ti], Ct[ti], np.array(tgt), np.array(wt)
        P, _ = proj(X, pl); mid = np.where(body & (np.abs(X[:, 0]) < 1e-4) & (P[:, 1] > mk[-1, 1]-12) & (P[:, 0] > mk[-1, 0]+8))[0]; mid = mid[np.argsort(P[mid, 0])]
        lo_ = [i for i in mid if P[i, 1] < mk[-1, 1]+14 and P[i, 0] < mk[-1, 0]+150]; xs = P[lo_, 0]; f = (xs-mk[-1, 0])/(xs.max()-mk[-1, 0])
        g_ = np.array([(RM[0]+t*(468-RM[0]), np.interp(t, [0, .2, .8, 1], [RM[1], 839, 829, 826])) for t in f]); SUB = len(lo_)
        FIXC = np.vstack([FIXC[0], np.stack([lo_, lo_], 1)]), np.r_[FIXC[1], np.zeros(SUB)], np.vstack([FIXC[2], g_]), np.r_[FIXC[3], np.full(SUB, .8)]
    V2, t2, tgt, wt = FIXC
    e = earpts(X, pl); PV, PW = V1[list(PROF)], W1[list(PROF)]; ek = list(EARP)
    vi = np.concatenate([V1.ravel(), V2.ravel(), PV.ravel(), [e[k] for k in ek], V5.ravel()]); u, inv = np.unique(vi, return_inverse=True); Bu = X[u]; Du = DS[:, u]
    n1, n2, n3 = V1.size, V2.size, PV.size; I1 = inv[:n1].reshape(-1, 3); I2 = inv[n1:n1+n2].reshape(-1, 2); I3 = inv[n1+n2:n1+n2+n3].reshape(-1, 3); I4 = inv[n1+n2+n3:n1+n2+n3+len(ek)]; I5 = inv[n1+n2+n3+len(ek):].reshape(-1, 3)
    def res(q, parts=False):
        dw = q[:nw]; Y = Bu + np.tensordot(dw, Du, 1); a, b, cq = q[nw:nw+6]*PS, q[nw+6:nw+12]*PS, q[nw+12:]*PS
        P5 = (proj((Y[I5]*W5[..., None]).sum(1), cq)[0]-RQ)*wq[:, None]*K1
        P1 = (proj((Y[I1]*W1[..., None]).sum(1), a)[0]-RL)*wl[:, None]*K1
        P2 = (proj(Y[I2[:, 0]]*(1-t2[:, None])+Y[I2[:, 1]]*t2[:, None], b)[0]-tgt)*wt[:, None]*K2
        P3 = (proj((Y[I3]*PW[..., None]).sum(1), b)[0]-np.array(list(PROF.values())))*1.5
        P4 = (proj(Y[I4], b)[0]-np.array([EARP[k] for k in ek]))*.8
        yaw = Ro.from_rotvec(b[:3]).as_euler('zxy', degrees=True); fr = Ro.from_rotvec(a[:3]).as_euler('zxy', degrees=True)
        pr = [(yaw[0]+YAW)*30, yaw[2]*10, fr[0]*10, fr[2]*10, (b[5]/a[5]-1)*3000, yaw[1]*10, fr[1]*10, (cq[5]/a[5]-1)*1500]
        return np.concatenate([P1.ravel(), P2.ravel(), P3.ravel(), P4.ravel(), P5.ravel(), (w+dw)*REG, pr])
    # Gauss-Newton: dao ham giai tich theo thong so hinh dang, sai phan theo may anh; IRLS chong diem ngoai lai
    q = np.r_[np.zeros(nw), pf/PS, pl/PS, pq/PS]; lo = np.r_[LO-w, [-np.inf]*18]; hi = np.r_[HI-w, [np.inf]*18]
    A1 = np.einsum('kpvc,pv->kpc', Du[:, I1], W1); A2 = Du[:, I2[:, 0]]*(1-t2[None, :, None])+Du[:, I2[:, 1]]*t2[None, :, None]; A3 = np.einsum('kpvc,pv->kpc', Du[:, I3], PW); A4 = Du[:, I4]; A5 = np.einsum('kpvc,pv->kpc', Du[:, I5], W5)
    def jac(q):
        Y = Bu+np.tensordot(q[:nw], Du, 1); a, b, cq = q[nw:nw+6]*PS, q[nw+6:nw+12]*PS, q[nw+12:]*PS; J = np.zeros((len(r), len(q))); o = 0
        for Q, A, c, wgt in ((( Y[I1]*W1[..., None]).sum(1), A1, a, wl[:, None]*K1*np.ones(2)), (Y[I2[:, 0]]*(1-t2[:, None])+Y[I2[:, 1]]*t2[:, None], A2, b, wt[:, None]*K2), ((Y[I3]*PW[..., None]).sum(1), A3, b, np.full((len(I3), 2), 1.5)), (Y[I4], A4, b, np.full((len(I4), 2), .8)), ((Y[I5]*W5[..., None]).sum(1), A5, cq, wq[:, None]*K1*np.ones(2))):
            R = Ro.from_rotvec(c[:3]).as_matrix(); Yc = (Q-C0) @ R.T; k = c[5]*DIST/(DIST+Yc[:, 1]); d = A @ R.T; dk = -k/(DIST+Yc[:, 1])*d[..., 1]
            Jx = (k*d[..., 0]+dk*Yc[:, 0])*wgt[:, 0]; Jy = -(k*d[..., 2]+dk*Yc[:, 2])*wgt[:, 1]; n = len(Q); J[o:o+2*n:2, :nw] = Jx.T; J[o+1:o+2*n:2, :nw] = Jy.T; o += 2*n
        J[o:o+nw, :nw] = np.diag(REG)
        for j in range(nw, nw+18): e = q.copy(); e[j] += 1e-4; J[:, j] = (res(e)-r)/1e-4
        return J
    for _ in range(int(os.environ.get('NFEV', 4))):
        r = res(q); J = jac(q); nd = len(r)-nw-8; iw = np.ones(len(r)); iw[:nd] = 1/np.sqrt(1+(r[:nd]/12)**2); fix = np.zeros(len(q), bool)
        if not free: fix[:nw] = True
        JT = J.T*iw; HH = JT @ J+np.eye(len(q))*1e-6; gg = -JT @ r; dq = np.zeros(len(q))
        for _k in range(6):
            fr_ = ~fix; dq[fr_] = np.linalg.solve(HH[np.ix_(fr_, fr_)], gg[fr_]-HH[np.ix_(fr_, fix)] @ dq[fix]); bad = fr_ & ((q+dq < lo-1e-9) | (q+dq > hi+1e-9))
            if not bad.any(): break
            dq[bad] = np.clip(q+dq, lo, hi)[bad]-q[bad]; fix |= bad
        cost = lambda v: (144*2*(np.sqrt(1+(v[:nd]/12)**2)-1)).sum()+(v[nd:]**2).sum()
        c0 = cost(r); al = 1.
        while al > .02:
            qn = q+al*dq; qn[:nw] = np.clip(qn[:nw], lo[:nw], hi[:nw])
            if cost(res(qn)) < c0: q = qn; break
            al *= .5
        else: break
    return np.clip(w+q[:nw], LO, HI), q[nw:nw+6]*PS, q[nw+6:nw+12]*PS, q[nw+12:]*PS
K1 = .35; K2 = np.array([2.5, 1.2])
PS = np.array([.05, .05, .05, 10, 10, 50.])
def NOSEWIN(X, p):
    P = proj(X, p)[0]; nv = z['g_nose'] if 'g_nose' in z else np.abs(DS[[i for i, n in enumerate(names) if n.startswith('nose/')]]).max((0, 2)) > 5e-4; nv &= body; i = np.where(nv)[0]; t = P[i[P[i, 0].argmin()], 1]
    ch = np.where(z['g_chin'] if 'g_chin' in z else body & (np.abs(DS[names.index('chin/chin-prominent-incr')]).max(1) > 2e-3))[0]; return t-40, P[ch, 1].max()-3
def measure(X, pf, pl, LF, LQ=None):
    e = np.linalg.norm(LF-RL, axis=1); inn = np.setdiff1d(np.arange(478), OVAL); V2, t2, tgt, wt = FIXC; Q = proj(X[V2[:, 0]]*(1-t2[:, None])+X[V2[:, 1]]*t2[:, None], pl)[0][:len(wt)-SUB]; c = cKDTree(RCD).query(Q)[0]; K = Q[:48:6]; rk = np.vstack([RK, [RM]])
    jaw = [k for k in OVAL if k not in FOREH]
    eq = np.linalg.norm(LQ-RQ, axis=1); jq = [k for k in OVAL if k not in FOREH+[454]]
    return dict(quarter_mean_pct=100*eq[inn].mean()/IOD, quarter_jaw_pct=100*eq[jq].mean()/IOD, front_mean_pct=100*e[inn].mean()/IOD, front_p95_pct=100*np.percentile(e[inn], 95)/IOD, jaw_pct=100*e[jaw].mean()/IOD, profile_mean_pct=100*c.mean()/IOD, profile_max_pct=100*c.max()/IOD, keys_pct=(100*np.linalg.norm(K-rk[:len(K)], axis=1)/IOD).round(1).tolist())
if __name__ == '__main__':
    t0 = time.time(); w = np.zeros(nw); X = shape(w); pf, pl = initpose()
    print('thong so', nw, 'tam giac dau', len(TRI), 'moc vien anh', RK.round().tolist(), 'IOD', IOD)
    # dat may anh so bo
    P = proj(X, pf)[0]; eye = np.r_[P[eL].mean(0), P[eR].mean(0)].reshape(2, 2); k = np.linalg.norm(RL[473]-RL[468])/np.linalg.norm(eye[0]-eye[1]); pf[5] *= k; pl[5] *= k
    P = proj(X, pf)[0]; pf[3:5] += (RL[473]+RL[468])/2-(P[eL].mean(0)+P[eR].mean(0))/2
    C = contour(X, pl)[0]; nw_ = NOSEWIN(X, pl); K = seqkeys(C, *nw_); pl[3:5] += RK[0]-K[0]
    hist = []; NA, NB = int(os.environ.get('NA', 5)), int(os.environ.get('NB', 5))
    pq = pf.copy(); pq[:3] = Ro.from_euler('z', -32, degrees=True).as_rotvec(); pq[3] -= 100
    if os.environ.get('TEST'): pq = np.load(W+'/fit3.npz')['pq']
    if os.environ.get('TEST'):                    # kiem tra mo hinh khop 2 anh tren goc chua tung thay: chi giai may anh
        o = np.load(W+'/fit2view.npz'); X = o['X']; pf, pl = o['pf'], o['pl']; B = X; w = np.zeros(nw); FIXC = None
    for it in range(NA+NB+1):
        LF = lms(render(X, pf, W+'/cur.png', res=627, spp=8)); LQ = lms(render(X, pq, W+'/curq.png', res=627, spp=8))
        if it < 3 or os.environ.get('TEST'): w, pf, pl, pq = solve(X, w, pf, pl, LF, free=False, pq=pq, LQ=LQ)
        m = measure(X, pf, pl, LF, LQ); m = {k: (round(float(v), 2) if not isinstance(v, list) else v) for k, v in m.items()}; hist.append(m); print(it, round(time.time()-t0), m, flush=True)
        if os.environ.get('TEST') and it == 5:
            json.dump(m, open(OUT+'test_goc_moi.json', 'w')); np.savez(W+'/fit2q.npz', X=X, pf=pf, pl=pl, pq=pq, LF=LF, LQ=LQ); print('goc chech', Ro.from_rotvec(pq[:3]).as_euler('zxy', degrees=True)); sys.exit()
        if it == 2: np.savez(W+'/default.npz', X=X, pf=pf, pl=pl, pq=pq, LF=LF, LQ=LQ)
        if os.environ.get('TEST'): continue
        if it == NA: addfree(X, LF, pf); w = np.r_[w, np.zeros(nw-len(w))]; print('them co so mem', nw)
        if it == NA+NB: break
        w, pf, pl, pq = solve(X, w, pf, pl, LF, pq=pq, LQ=LQ); X = shape(w)
    np.savez(W+'/fit3.npz', X=X, w=w, pf=pf, pl=pl, pq=pq, LF=LF, LQ=LQ); print('goc', [Ro.from_rotvec(p[:3]).as_euler('zxy', degrees=True).round(1).tolist() for p in (pf, pl, pq)])
    json.dump(dict(buoc=hist, NA=NA), open(OUT+'fit.json', 'w'), indent=1)
