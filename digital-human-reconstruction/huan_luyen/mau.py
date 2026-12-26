"""Chuyen cac doan mocap CMU + mau tu dong.js thanh qpos cho mo hinh vat ly. Truc MuJoCo: X truoc, Y trai, Z len.
   python huan_luyen/mau.py thu_muc_mocap khung_js.json viewer_dong/nguoi.glb huan_luyen/mau.npz huan_luyen/nguoi.xml"""
import sys, os; sys.path.insert(0, 'chuyen_dong')
from bvh import *
from scipy.ndimage import gaussian_filter1d as g1
import mujoco
M, js, glb, ra, xml = sys.argv[1:6]; H, par = xuong(glb); u = lambda v: v/np.linalg.norm(v); LEG = np.linalg.norm(H['thigh_l']-H['calf_l'])+np.linalg.norm(H['calf_l']-H['foot_l'])
MAP = dict(pelvis='root', spine_03='thorax', head='head'); DIR = {}
for s, c in (('_l', 'l'), ('_r', 'r')): MAP.update({'upperarm'+s: c+'humerus', 'lowerarm'+s: c+'radius', 'thigh'+s: c+'femur', 'calf'+s: c+'tibia', 'foot'+s: c+'foot'}); DIR.update({'upperarm'+s: ('lowerarm'+s, c+'radius'), 'lowerarm'+s: ('hand'+s, c+'wrist'), 'thigh'+s: ('calf'+s, c+'tibia'), 'calf'+s: ('foot'+s, c+'foot')})
def nap(k):
    b = doc(f'{M}/{k}.bvh'); st = round(1/b['dt']/30); ix = {n: i for i, n in enumerate(b['ten'])}; return b, ix, {k_: b['R'][ix[m]][::st] for k_, m in MAP.items()}, b['P'][::st]
b, ix, R, P = nap('82_08'); hip = (P[:, ix['lfemur']]-P[:, ix['rfemur']])[5:240]; F0 = Ro.from_rotvec([0, -float(np.mean(np.arctan2(-hip[:, 2], hip[:, 0]))), 0]); CAL = {k: (F0*R[k][5:240]).mean().inv() for k in MAP if k not in DIR}      # than, dau, ban chan: goc theo luc dung yen
def nguon(k, a, z):
    b, ix, R, P = nap(k); G = {}
    for n in MAP:
        if n in DIR: d1, d2 = u(H[DIR[n][0]]-H[n]), u(b['off'][ix[DIR[n][1]]]); G[n] = R[n]*Ro.from_quat(np.r_[np.cross(d1, d2), 1+d1@d2])
        else: G[n] = R[n]*CAL[n]
    sc = LEG/(np.linalg.norm(b['off'][ix['ltibia']])+np.linalg.norm(b['off'][ix['lfoot']])); s = slice(int(a*30), int(z*30) if z else None); return {n: G[n][s] for n in G}, P[s, 0]*sc
def tu_js():
    F = json.load(open(js)); q = lambda k: Ro.from_quat([f['L'][k] for f in F]); W = {}
    for k in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head', *(a+s for s in ('_l', '_r') for a in ('clavicle', 'upperarm', 'lowerarm', 'thigh', 'calf', 'foot'))): p = {'spine_01': 'pelvis', 'spine_02': 'spine_01', 'spine_03': 'spine_02', 'neck_01': 'spine_03', 'head': 'neck_01'}.get(k) or ({'clavicle': 'spine_03', 'upperarm': 'clavicle'+k[-2:], 'lowerarm': 'upperarm'+k[-2:], 'thigh': 'pelvis', 'calf': 'thigh'+k[-2:], 'foot': 'calf'+k[-2:]}[k[:-2]] if k != 'pelvis' else None); W[k] = W[p]*q(k) if p else q(k)
    return {n: W[n] for n in MAP}, np.array([f['p'] for f in F])
CLIP = [('di_thuong', '82_08', 6, 0), ('di_nhieu_huong', '09_12', 0, 0), ('chay', '111_24', 0, 0), ('chay_vong', '38_03', 0, 0), ('chay_dung', '104_10', 0, 0), ('chay_nhay', '49_04', 0, 0), ('nhay_cao', '13_10', 0, 0), ('nhay_tai_cho', '49_02', 0, 0)]
X = {n: nguon(k, a, z) for n, k, a, z in CLIP}; X['di_tu_do'] = tu_js()
# truc khuyu, goi: huong gap chinh rut tu du lieu
def truc(p, c):
    r = np.vstack([(X[k][0][p].inv()*X[k][0][c]).as_rotvec() for k in X if k != 'di_tu_do']); v = np.linalg.svd(r.T@r)[0][:, 0]; return v*np.sign((r@v).mean())
AX = {c+s: truc(p+s, c+s) for s in ('_l', '_r') for c, p in (('lowerarm', 'upperarm'), ('calf', 'thigh'))}; print({k: v.round(2).tolist() for k, v in AX.items()})
m3 = lambda v: np.array([v[2], v[0], v[1]]); t = lambda v: ' '.join(f'{x:.5f}' for x in v); mR = lambda r: Ro.from_quat(r.as_quat()[:, [2, 0, 1, 3]])
KP = dict(spine=(300, 12, 180), neck=(40, 2, 25), upperarm=(80, 4, 60), lowerarm=(50, 2.5, 45), thigh=(300, 10, 200), calf=(300, 8, 220), foot=(150, 5, 130)); act = []
def kh(n, kieu, ax=None):
    kp, kd, f = KP[kieu]; A = [('y', '0 1 0'), ('x', '1 0 0'), ('z', '0 0 1')] if ax is None else [('', t(m3(ax)))]; A = A[:2] if kieu == 'foot' else A; o = ''
    for s, a in A: o += f'<joint name="{n}{s}" axis="{a}" damping="{kd}" armature=".02"/>'; act.append(f'<position joint="{n}{s}" kp="{kp}" forcerange="{-f} {f}"/>')
    return o
cap = lambda a, b_, r, m: f'<geom type="capsule" fromto="{t(m3(a))} {t(m3(b_))}" size="{r}" mass="{m}"/>'
def than(n, p, trong): return f'<body name="{n}" pos="{t(m3(H[n]-H[p]))}">{trong}</body>'
O = np.zeros(3); D = lambda a, b_: H[a]-H[b_]
def tay(s): return than('upperarm'+s, 'spine_03', kh('vai'+s, 'upperarm')+cap(O, D('lowerarm'+s, 'upperarm'+s), .036, 1.5)+than('lowerarm'+s, 'upperarm'+s, kh('khuyu'+s, 'lowerarm', AX['lowerarm'+s])+cap(O, D('hand'+s, 'lowerarm'+s), .028, .9)+cap(D('hand'+s, 'lowerarm'+s), D('hand'+s, 'lowerarm'+s)*1.45, .024, .4)))
def chan(s):
    b_, a = D('ball'+s, 'foot'+s), H['foot'+s][1]; san = ''.join(f'<geom name="de{s}{i}" type="sphere" size=".02" mass=".05" pos="{t(m3([b_[0]*z/.09+x, .02-a, z]))}" contype="1" conaffinity="0" friction="1"/>' for i, (x, z) in enumerate([(-.025, -.05), (.025, -.05), (-.036, .1), (.036, .1), (0, .15)]))
    return than('thigh'+s, 'pelvis', kh('hong'+s, 'thigh')+cap(O, D('calf'+s, 'thigh'+s), .062, 7.5)+than('calf'+s, 'thigh'+s, kh('goi'+s, 'calf', AX['calf'+s])+cap(O, D('foot'+s, 'calf'+s), .045, 2.6)+than('foot'+s, 'calf'+s, kh('co'+s, 'foot')+cap([0, -a+.04, -.03], [0, -a+.035, .1], .03, .55)+san)))
lung = '<body name="spine_03" pos="%s">' % t(m3(D('spine_02', 'pelvis')))+kh('lung', 'spine'); off = H['spine_03']-H['spine_02']; T2 = H['spine_02']
H = dict(H); H0 = H['spine_03'].copy(); H['spine_03'] = T2                                                                 # khop lung dat o spine_02
tr = lung+cap([0, .04, 0], [0, .2, 0], .095, 14)+than('head', 'spine_03', kh('co', 'neck')+cap([0, .02, .01], [0, .12, .02], .075, 4)).replace(t(m3(H['head']-T2)), t(m3(H['neck_01']-T2)))+tay('_l')+tay('_r')+'</body>'
open(xml, 'w').write(f'''<mujoco model="nguoi"><compiler angle="radian"/><option timestep="0.006666667" integrator="implicitfast" iterations="4" ls_iterations="6"><flag eulerdamp="disable"/></option>
<default><geom contype="0" conaffinity="0"/></default><worldbody><geom name="san" type="plane" size="0 0 1" contype="0" conaffinity="1" friction="1"/>
<body name="pelvis" pos="{t(m3(H['pelvis']))}"><freejoint/>{cap([-.06, 0, 0], [.06, 0, 0], .1, 9)}{tr}{chan('_l')}{chan('_r')}</body></worldbody><actuator>{"".join(act)}</actuator></mujoco>''')
m = mujoco.MjModel.from_xml_path(xml); d = mujoco.MjData(m); print('nq', m.nq, 'nv', m.nv, 'nu', m.nu, 'nang kg', round(float(m.body_mass.sum()), 1)); jn = [m.joint(i).name for i in range(1, m.njnt)]; de = [i for i in range(m.ngeom) if m.geom(i).name.startswith('de')]
def ghep(G, P):
    rel = {}; ba = lambda r: np.unwrap(mR(r).as_euler('YXZ'), axis=0)
    rel['lung'] = ba(G['pelvis'].inv()*G['spine_03']); rel['co'] = ba(G['spine_03'].inv()*G['head'])
    for s in ('_l', '_r'): rel['vai'+s] = ba(G['spine_03'].inv()*G['upperarm'+s]); rel['hong'+s] = ba(G['pelvis'].inv()*G['thigh'+s]); rel['co'+s] = ba(G['calf'+s].inv()*G['foot'+s]); rel['khuyu'+s] = (G['upperarm'+s].inv()*G['lowerarm'+s]).as_rotvec()@AX['lowerarm'+s]; rel['goi'+s] = (G['thigh'+s].inv()*G['calf'+s]).as_rotvec()@AX['calf'+s]
    n = len(P); Q = np.zeros((n, m.nq)); Q[:, :3] = P[:, [2, 0, 1]]; q = mR(G['pelvis']).as_quat(); q = q*np.cumprod(np.r_[1, np.where((q[1:]*q[:-1]).sum(1) < 0, -1, 1)])[:, None]; Q[:, 3:7] = q[:, [3, 0, 1, 2]]
    for i, j in enumerate(jn): k, a = (j[:-1], 'yxz'.index(j[-1])) if j[-1] in 'xyz' else (j, None); r = rel[k]; Q[:, 7+i] = r[:, a] if a is not None else r
    if n > 9: Q[:, 7:] = g1(Q[:, 7:], .7, axis=0)
    def day(): 
        z = []
        for x in Q: d.qpos[:] = x; mujoco.mj_kinematics(m, d); z.append(d.geom_xpos[de, 2].min()-.02)
        return np.array(z)
    z = day(); Q[:, 2] -= np.percentile(z, 10); return Q.astype(np.float32), day()
out = {}
for k, (G, P) in X.items():
    Q, z = ghep(G, P); out[k] = Q; v = np.linalg.norm(np.diff(Q[:, :2], axis=0), axis=1)*30; print(f'{k:16s} {len(Q)/30:5.1f}s toc do tb {v.mean():.2f} max {np.percentile(v, 98):.2f} m/s | day chan min {z.min()*100:.1f} max {z.max()*100:.1f} cm | goc max {np.abs(Q[:, 7:]).max():.2f}')
np.savez_compressed(ra, ten=np.array(list(out)), khop=np.array(jn), **out)
