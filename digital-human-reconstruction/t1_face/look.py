"""Dau co da + mat + mi + toc soi, render Cycles. Chi dung de danh gia muc giong (chua phai ban web)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit; from fit import *
from skin import VT, FV, FT, FM, q, X, PO, hairmask
from mathutils import Matrix, Vector
fit.PF = q['pf']; rng = np.random.default_rng(7); sm = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1)); un = lambda v: v/np.linalg.norm(v, axis=-1, keepdims=True)
def unproj(p, px, py, depth):
    """diem anh -> 3D tai toa do doc truc nhin cho truoc"""
    k = p[5]*DIST/(DIST+depth); Y = np.stack([(px-p[3])/k, depth, -(py-p[4])/k], -1); return Y @ Ro.from_rotvec(p[:3]).as_matrix()+C0
# ---- hinh hoc so
ear_ = z['g_ears']; PLX, PLD = proj(X, PO['left']); near_ = body & (X[:, 0] > .03)
def lv(x, y): dd = np.linalg.norm(PLX-[x, y], axis=1); dd[~near_] = 1e9; k = np.argsort(dd)[:12]; return X[k[PLD[k].argmin()]]
EB = lv(640, 648); vb = np.where(body)[0]; hv = vb[X[vb, 2] > lv(640, 648)[2]]; c0 = np.array([0, (X[hv, 1].min()+X[hv, 1].max())/2, lv(692, 466)[2]]); ET = lv(692, 466)
Q = X[vb]-c0; kd = cKDTree(un(Q)[Q[:, 2] > -.07]); rad = np.linalg.norm(Q, axis=1)[Q[:, 2] > -.07]
def skull(d): dd, i = kd.query(un(d), 6); w_ = 1/(dd+1e-4); return (rad[i]*w_).sum(-1)/w_.sum(-1)
def surf(d, h=0.): return c0+un(d)*(skull(d)+h)[..., None]
def scalp():
    n = len(X); P = {v: proj(X, PO[v]) for v in PO}; t = np.vstack([FV[:, [0, 1, 2]], FV[:, [0, 2, 3]]]); fn = np.cross(X[t[:, 1]]-X[t[:, 0]], X[t[:, 2]]-X[t[:, 0]]); vn = np.zeros((n, 3))
    for i in range(3): np.add.at(vn, t[:, i], fn)
    vn = un(vn+1e-15); skin = np.zeros(n, bool); XM = X*[-1, 1, 1]
    for v in PO:
        hm = cv2.dilate(hairmask(v), np.ones((5, 5))); R = Ro.from_rotvec(PO[v][:3]).as_matrix(); cam = C0+R.T@np.array([0, -DIST, 0])
        for mir in ((0,) if v == 'front' else (0, 1)):
            Y = XM if mir else X; m = vn*[-1, 1, 1] if mir else vn; p = proj(Y, PO[v])[0].round().astype(int).clip(0, 1253); vis = ((un(cam-Y)*m).sum(1) > .3) & ((v == 'left') | ((np.abs(X[:, 0]) < .056) & (X[:, 1] < ET[1]-.052))); skin |= vis & (hm[p[:, 1], p[:, 0]] == 0) & (p[:, 1] > 20)
    d = X-c0; EM = np.zeros(ref['left'].shape[:2], np.uint8); cv2.ellipse(EM, (678, 552), (52, 90), 15, 0, 360, 1, -1); XS = X*[1, 1, 1]; XS[:, 0] = np.abs(XS[:, 0]); pe = proj(XS, PO['left'])[0].round().astype(int).clip(0, 1253); inear = (EM[pe[:, 1], pe[:, 0]] > 0) & (XS[:, 0] > .05); up = body & ~inear & (X[:, 2] > EB[2]-.022) & ((X[:, 1] > ET[1]+.012) | (X[:, 2] > ET[2]-.016)); brow = (X[hit(q['LF'][[105, 334]], X, PO['front'])[0]]).mean((0, 1))[2]
    m = up & ~(skin & (X[:, 1] < c0[1]+.03)) & ((X[:, 1] > ET[1]-.004) | (X[:, 2] > ET[2]-.014)) & ((X[:, 1] > ET[1]-.042) | (X[:, 2] > brow+.004)) & ((X[:, 2] > EB[2]+.008) | (np.abs(X[:, 0]) < .044))
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.vstack([FV[:, [i, (i+1) % 4]] for i in range(4)]); e = e[m[e].all(1)]; lb = connected_components(coo_matrix((np.ones(len(e)), e.T), (n, n)))[1]; v, c = np.unique(lb[m], return_counts=True); return m & (lb == v[c.argmax()]), vn
SC, VNN = scalp(); BUN = unproj(PO['left'], 1000., 330., 0.); BUN[0] = 0; BR = .040
def sample(n):
    t = np.vstack([FV[:, [0, 1, 2]], FV[:, [0, 2, 3]]]); t = t[SC[t].sum(1) >= 2]; a = np.linalg.norm(np.cross(X[t[:, 1]]-X[t[:, 0]], X[t[:, 2]]-X[t[:, 0]]), axis=1); i = rng.choice(len(t), n, p=a/a.sum()); u = rng.dirichlet([1, 1, 1], n); return (X[t[i]]*u[..., None]).sum(1)
def main_hair(n=62000, K=28):
    p = sample(n); s = np.where(p[:, 0]+rng.normal(0, .0008, n) >= 0, 1., -1.); d0 = un(p-c0); att = un(BUN-c0-np.array([0, .016, 0])); front = sm((-.0-(p[:, 1]-c0[1]))/.075)*sm((p[:, 2]-c0[2]+.02)/.05)
    wp = np.stack([s*(abs(ET[0])+.004), np.full(n, ET[1]-.012), np.full(n, ET[2]+.012)], 1)-c0; wp = un(wp); mid = un(d0+att+np.array([0, 0, .15])); low = sm((c0[2]+.03-p[:, 2])/.05); m = un(mid*(1-.72*front[:, None])+wp*.72*front[:, None])
    grp = cKDTree(d0[:700]).query(d0)[1]; gl = rng.normal(0, 1, 700)[grp]; gx = rng.normal(0, .035, (700, 3))[grp]; t = np.linspace(0, 1, K)[None, :, None]; m = un(m+gx)
    D_ = un((1-t)**2*d0[:, None]+2*t*(1-t)*m[:, None]*1.15+t**2*att); r_ = skull(D_.reshape(-1, 3)).reshape(n, K); lay = rng.random(n)**.45; 
    lift = np.sin(np.pi*np.clip(t[..., 0]*.96+.0, 0, 1))**.55*((.004+.0016*gl)[:, None]+(.008+.032*sm((D_[..., 2]+.0)/.9))*lay[:, None]); bump = .0006*np.sin(t[..., 0]*rng.uniform(6, 14, n)[:, None]+rng.uniform(0, 6, n)[:, None]); E = c0+D_*(r_+lift+bump)[..., None]
    end = BUN-np.array([0, .014, 0])+rng.normal(0, .007, (n, 3)); k = sm((t-.86)/.14); return E*(1-k)+end[:, None]*k
def bun(n=15000, K=40):
    ax = un(BUN-c0); e1 = np.array([1., 0, 0]); e2 = np.cross(ax, e1); out = []; g = rng.integers(0, 5, n); th0 = g*2*np.pi/5+rng.normal(0, .22, n); t = np.linspace(0, 1, K)[None]; th = th0[:, None]+t*rng.uniform(2.2, 3.4, n)[:, None]; u = rng.random(n)*2*np.pi; w_ = np.sqrt(rng.uniform(.55, 1, n))
    tw = u[:, None]+t*2.4; rr = BR*(.56+.44*w_[:, None]*np.cos(tw)*(.94+.06*np.sin(5*th+1.))); hh = BR*.72*w_[:, None]*np.sin(tw)*(1+.06*np.sin(5*th)); return BUN+rr[..., None]*(np.cos(th)[..., None]*e1+np.sin(th)[..., None]*e2)+hh[..., None]*ax
def bez(C_, K):
    """Catmull-Rom qua cac diem dieu khien"""
    n, m = C_.shape[:2]; from scipy.interpolate import CubicSpline; return CubicSpline(np.linspace(0, 1, m), C_, axis=1)(np.linspace(0, 1, K))
def locks():
    o = []; pf = PO['front']
    def lock(px, dep, n, sp, tip):
        c = np.array([unproj(pf, np.array(a, float), np.array(b, float), np.array(e)) for (a, b), e in zip(px, dep)]); j = rng.normal(0, 1, (n, 1, 3))*np.array(sp)[None, :, None]*[1., .7, .5]; j2 = rng.normal(0, .0011, (n, len(c), 3)); G = bez(c[None]+j+j2, 36); L = rng.uniform(tip, 1, n)
        S = np.array([[np.interp(np.linspace(0, l, 36), np.linspace(0, 1, 36), G[i, :, a]) for a in range(3)] for i, l in enumerate(L)]).transpose(0, 2, 1)
        v = S-c0; R_ = np.linalg.norm(v, axis=2); sk = skull(v.reshape(-1, 3)).reshape(R_.shape); lay = rng.random((n, 1)); tgt = np.clip(R_, sk+.002, sk+.006+.010*lay); k = sm((S[..., 2]-EB[2])/.03); return c0+un(v)*(tgt*k+R_*(1-k))[..., None]
    def dep(px, off):
        r = []
        for (a, b), e in zip(px, off):
            P, d = proj(X, pf); dd = np.linalg.norm(P-[a, b], axis=1); dd[~body] = 1e9; k = np.argsort(dd)[:40]; r.append(d[k].min()-e if len(r) < 5 else r[-1]-.007)
        return r
    for sd in (-1, 1):
        f = lambda a: 627+sd*a
        px = [(f(8), 235), (f(95), 300), (f(185), 400), (f(238), 500), (f(262), 600), (f(243), 710), (f(170), 850)]; o.append(lock(px, dep(px, [.004, .009, .006, .003, .002, .002, .003]), 330, [.002, .006, .006, .005, .0045, .004, .0035], .72))
        px = [(f(20), 225), (f(130), 290), (f(225), 400), (f(275), 520), (f(285), 640), (f(262), 760), (f(215), 900)]; o.append(lock(px, dep(px, [.004, .011, .006, .002, .0, .0, .002]), 240, [.002, .007, .006, .006, .006, .006, .007], .65))
        px = [(f(4), 240), (f(50), 300), (f(105), 385), (f(170), 470)]; o.append(lock(px, dep(px, [.003, .006, .006, .006]), 42, [.002, .005, .008, .010], .6))
    return o
def fly(M, n=260):
    i = rng.choice(len(M), n); s = M[i].copy(); t = np.linspace(0, 1, s.shape[1])[None, :, None]; o = un(s-c0); return s+o*(np.sin(np.pi*t)*rng.uniform(.001, .009, (n, 1, 1)))+np.cumsum(rng.normal(0, .0005, s.shape), 1)
def lashes():
    o = []; LF = q['LF']
    for sd, (up, lo) in enumerate((([33, 246, 161, 160, 159, 158, 157, 173], [7, 163, 144, 145, 153, 154]), ([263, 466, 388, 387, 386, 385, 384, 398], [249, 390, 373, 374, 380, 381]))):
        e = X[eR if sd == 0 else eL]; ce = (e.max(0)+e.min(0))/2; sg = -1 if sd == 0 else 1
        for ids, n, ln, uz in ((up, 170, .0085, 1.), (lo, 50, .0035, -1.)):
            V_, w_ = hit(LF[ids], X, PO['front']); P = (X[V_]*w_[..., None]).sum(1); t = rng.random(n)*(len(ids)-1); r = np.stack([np.interp(t, range(len(ids)), P[:, a]) for a in range(3)], 1); r += un(r-ce)*.0006
            out = (1-t/(len(ids)-1)); dr = np.stack([sg*(out*.9-.25)+rng.normal(0, .12, n), np.full(n, -1.), uz*np.full(n, .25)], 1); dr = un(dr); k = np.linspace(0, 1, 8)[None, :, None]; l = ln*rng.uniform(.65, 1, n)[:, None, None]*(.65+.45*out[:, None, None])
            o.append(r[:, None]+dr[:, None]*l*k+np.array([0, 0, uz])*l*.75*k**2)
    return o
def curves(name, S, r0, mt, taper=.35):
    n, K = S.shape[:2]; h = bpy.data.hair_curves.new(name); h.add_curves([K]*n); h.attributes['position'].data.foreach_set('vector', S.astype(np.float32).ravel()); a = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.tile(r0*(1-(1-taper)*np.linspace(0, 1, K)**2), n).astype(np.float32)); h.materials.append(mt); o = bpy.data.objects.new(name, h); bpy.context.scene.collection.objects.link(o)
def eyetex():
    H_, W_ = 1024, 1024; r = np.random.default_rng(1); ph = np.linspace(0, np.pi, H_)[:, None]; th = np.linspace(0, 2*np.pi, W_)[None]; I = np.ones((H_, W_, 3))*[205, 207, 214]; fib = cv2.GaussianBlur(r.random((1, W_)).astype(np.float32), (0, 0), 1.5); fib = (fib-fib.mean())/fib.std()
    ri, rp = .52, .19; k = np.clip((ph-rp)/(ri-rp), 0, 1); iris = np.array([20, 27, 40])*(1+.18*fib[..., None]*np.ones((H_, 1, 1)))*(.75+.7*np.sin(np.pi*k)[..., None]); iris = iris*(1-.65*sm((ph-ri*.84)/(ri*.16)))[..., None]; a = sm((ri+.02-ph)/.04)[..., None]; I = I*(1-a)+iris*a; b = sm((rp+.012-ph)/.024)[..., None]; I = I*(1-b)+np.array([8, 8, 9])*b; cv2.imwrite(W+'/eye.png', I.clip(0, 255))
def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; b = nt.nodes['Background']; b.inputs[0].default_value = (.80, .81, .86, 1); b.inputs[1].default_value = .55
    ms = []
    for i in (0, 1):
        m = mat(f'da{i}', (1, 1, 1), .48); b = m.node_tree.nodes['Principled BSDF']; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{W}/skin{i}.png'); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Radius'].default_value = (.006, .0025, .0015); b.inputs['Specular IOR Level'].default_value = .35; ms.append(m)
    me = bpy.data.meshes.new('dau'); u, inv = np.unique(FV, return_inverse=True); inv = inv.reshape(FV.shape); fs = [f if f[2] != f[3] else f[:3] for f in inv.tolist()]; me.from_pydata(X[u].tolist(), [], fs); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('material_index', FM.astype(np.int32)); me.polygons.foreach_set('use_smooth', [True]*len(fs)); uv = me.uv_layers.new(); L_ = []
    for f, t, bk in zip(FV, FT, FM): L_ += (VT[t if f[2] != f[3] else t[:3]]-[float(bk), 0]).tolist()
    uv.data.foreach_set('uv', np.array(L_).ravel()); o = bpy.data.objects.new('dau', me); s.collection.objects.link(o); md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = 1
    eyetex(); em = mat('mat', (1, 1, 1), .06); em.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .13; t = em.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(W+'/eye.png'); em.node_tree.links.new(t.outputs[0], em.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    for k, e in enumerate((eL, eR)):
        P = X[e]; c = (P.max(0)+P.min(0))/2; r = (P[:, 0].max()-P[:, 0].min())/2*1.045; bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=r, location=c, rotation=gaze(X, c, r, k)); q_ = bpy.context.object; q_.data.materials.append(em); [setattr(f, 'use_smooth', True) for f in q_.data.polygons]
    hm = bpy.data.materials.new('toc'); hm.use_nodes = True; nt = hm.node_tree; nt.nodes.clear(); h = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; h.inputs['Color'].default_value = (.0045, .0032, .003, 1); h.inputs['IOR'].default_value = 1.42; out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(h.outputs[0], out.inputs[0]); h.inputs['Roughness'].default_value = .22; h.inputs['Radial Roughness'].default_value = .4; h.inputs['Random Roughness'].default_value = .3; None
    t = np.vstack([FV[:, [0, 1, 2]], FV[:, [0, 2, 3]]]); t = t[SC[t].all(1) & (np.abs(X[t][:, :, 0]).min(1) > .0025)]; Xs = X+VNN*.0009; sc = mesh('da_dau', Xs, np.hstack([t, t[:, 2:]]), [mat('dadau', (.03, .024, .022), .7)], np.zeros(len(t), np.int32))
    M = main_hair(); curves('chinh', M, .00010, hm); curves('bui', bun(), .00011, hm); curves('bay', fly(M), .00004, hm); [curves(f'lon{i}', S, .00006, hm) for i, S in enumerate(locks())]; lm_ = mat('mi', (.012, .010, .010), .5); [curves(f'mi{i}', S, .00010, lm_, .12) for i, S in enumerate(lashes())]
    print('toc', len(M), 'tai', ET.round(3), EB.round(3), 'bui', BUN.round(3)); return s
def shoot(s, p, path, res=700, spp=40):
    for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]: bpy.data.objects.remove(o)
    R = Ro.from_rotvec(p[:3]).as_matrix(); T = lambda v: Vector(C0+R.T @ np.array(v))
    for v, en, sz in (((-.7, -1.2, .7), 23, 1.2), ((.8, -1.2, .4), 18, 1.2), ((0, .9, 1.), 5, .8)):
        l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); l.data.energy = en; l.data.size = sz; s.collection.objects.link(l); l.location = T(v); l.rotation_euler = (Vector(C0)-l.location).to_track_quat('-Z', 'Y').to_euler()
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.sensor_width = 36; c.data.lens = 36*p[5]*DIST/SZ; c.data.clip_start = .01; ax = np.stack([R.T @ np.array([1, 0, 0]), R.T @ np.array([0, 0, 1]), R.T @ np.array([0, -1, 0])], 1); M = np.eye(4); M[:3, :3] = ax; M[:3, 3] = C0+R.T @ np.array([0, -DIST, 0]); c.matrix_world = Matrix(M.tolist()); c.data.shift_x = -(p[3]-SZ/2)/SZ; c.data.shift_y = (p[4]-SZ/2)/SZ
    s.render.resolution_x = s.render.resolution_y = res; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.render.filepath = path; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    s = scene(); vs = sys.argv[1].split(','); r = int(sys.argv[2]); n = int(sys.argv[3]); t0 = time.time()
    for v in vs:
        if v in PO: p = PO[v]
        else: p = PO['front'].copy(); p[:3] = Ro.from_euler('z', -float(v), degrees=True).as_rotvec()
        shoot(s, p, f'{W}/look_{v}.png', r, n); print(v, round(time.time()-t0, 1), flush=True)
