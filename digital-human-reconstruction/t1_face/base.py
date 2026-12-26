"""Khoi dong MPFB2 trong bpy, tao dau nen va ma tran cac thong so mat."""
import bpy, os, sys, glob, shutil, importlib, numpy as np
MPFB = os.environ['MPFB_SRC']            # .../mpfb2/src/mpfb
WORK = os.environ.get('T1_WORK', '/tmp/t1'); os.environ['BLENDER_USER_RESOURCES'] = WORK + '/bu'
DIRS = 'head forehead eyebrows eyes nose mouth chin cheek ears neck'.split()

def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d = WORK + '/repo'; os.makedirs(d, exist_ok=True)
    if not os.path.exists(d + '/mpfb'): shutil.copytree(MPFB, d + '/mpfb')
    bpy.context.preferences.extensions.repos.new(name='t1', module='t1', custom_directory=d, remote_url='')
    import addon_utils
    assert addon_utils.enable('bl_ext.t1.mpfb', default_set=True)
    g = lambda n, k: getattr(importlib.import_module('bl_ext.t1.mpfb.' + n), k)
    return g('services.humanservice', 'HumanService'), g('services.targetservice', 'TargetService'), g('entities.objectproperties', 'HumanObjectProperties')

def coords(h):
    n = len(h.data.vertices); k = h.data.shape_keys
    if not k: a = np.empty(n*3); h.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
    b = np.empty(n*3); k.key_blocks[0].data.foreach_get('co', b); o = b.copy()
    for q in k.key_blocks[1:]:
        a = np.empty(n*3); q.data.foreach_get('co', a); o += q.value*(a-b)
    return o.reshape(-1, 3)

def build(path):
    H, T, P = start(); h = H.create_human()
    def macro(**v):
        for k, x in v.items(): P.set_value(k, x, entity_reference=h)
        T.reapply_macro_details(h); return coords(h)
    f = dict(gender=0., age=.5, african=0., asian=1., caucasian=0.)
    B = macro(**f); D, N = [], []
    for n, v in dict(m_caucasian=dict(asian=0., caucasian=1.), m_young=dict(age=.35), m_weight=dict(weight=.8), m_thin=dict(weight=.2)).items():
        D.append(macro(**{**f, 'weight': .5, **v}) - B); N.append(n)
    macro(**{**f, 'weight': .5})
    root = MPFB + '/data/targets/'
    import gzip
    for d in DIRS:
        for p in sorted(glob.glob(f'{root}{d}/*.target.gz')):
            x = np.zeros_like(B)
            for l in gzip.open(p, 'rt'):
                t = l.split()
                if len(t) == 4 and t[0].isdigit(): x[int(t[0])] = [float(t[1])*.1, -float(t[3])*.1, float(t[2])*.1]
            D.append(x); N.append(d + '/' + os.path.basename(p)[:-10])
    vg = {g.name: g.index for g in h.vertex_groups}
    F = [list(p.vertices) for p in h.data.polygons]
    grp = {k: np.array([any(g.group == i for g in v.groups) for v in h.data.vertices]) for k, i in vg.items() if k in ('body', 'helper-l-eye', 'helper-r-eye')}
    np.savez_compressed(path, B=B, D=np.array(D, np.float32), N=N, F=np.array(F), groups=np.array(sorted(vg)), **{'g_'+k: v for k, v in grp.items()})
    # kiem doc file target dung don vi/truc: so voi cach nap cua MPFB
    b = coords(h); T.load_target(h, root+'nose/nose-volume-incr.target.gz', weight=1.); e = coords(h)-b
    print('sai lech don vi', np.abs(e - D[N.index('nose/nose-volume-incr')]).max(), 'do lon', np.abs(e).max())
if __name__ == '__main__':
    build(sys.argv[1])
    z = np.load(sys.argv[1]); print(z['B'].shape, z['D'].shape, {k: int(z[k].sum()) for k in z if k.startswith('g_')}); print([g for g in z['groups'] if 'eye' in g or g == 'body' or 'brow' in g or 'lip' in g.lower()][:40])
