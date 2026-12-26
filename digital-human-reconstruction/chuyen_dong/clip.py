"""Chuyen CMU 82_08 (dung yen roi di) thanh 2 doan lap: dung, buoc di; luu quaternion cuc bo theo bo xuong cua nhan vat.
   python chuyen_dong/clip.py mocap/82_08.bvh viewer_dong/nguoi.glb viewer_dong/clip.json"""
import sys; sys.path.insert(0, 'chuyen_dong')
from bvh import *
from scipy.spatial.transform import Slerp
from scipy.ndimage import gaussian_filter1d as g1
b = doc(sys.argv[1]); ix = {k: i for i, k in enumerate(b['ten'])}; H, par = xuong(sys.argv[2]); st = 4; fps = round(1/b['dt']/st); P = b['P'][::st]; R = [r[::st] for r in b['R']]; n = len(P)
MAP = dict(pelvis='root', spine_01='lowerback', spine_02='upperback', spine_03='thorax', neck_01='lowerneck', head='head')
for s, c in (('_l', 'l'), ('_r', 'r')): MAP.update({'clavicle'+s: c+'clavicle', 'upperarm'+s: c+'humerus', 'lowerarm'+s: c+'radius', 'hand'+s: c+'wrist', 'thigh'+s: c+'femur', 'calf'+s: c+'tibia', 'foot'+s: c+'foot', 'ball'+s: c+'toes'})
DIR = {}                                                                                    # xuong can khop huong: (con cua ta, con cua mocap)
for s, c in (('_l', 'l'), ('_r', 'r')): DIR.update({'upperarm'+s: ('lowerarm'+s, c+'radius'), 'lowerarm'+s: ('hand'+s, c+'wrist'), 'hand'+s: ('middle_01'+s, c+'hand'), 'thigh'+s: ('calf'+s, c+'tibia'), 'calf'+s: ('foot'+s, c+'foot')})
u = lambda v: v/np.linalg.norm(v)
hip = P[:, ix['lfemur']]-P[:, ix['rfemur']]; hd = np.unwrap(np.arctan2(-hip[:, 2], hip[:, 0])); hd = g1(hd, fps*.35); F = Ro.from_rotvec(np.outer(-hd, [0, 1, 0])); root = P[:, 0]; sc = (np.linalg.norm(H['thigh_l']-H['calf_l'])+np.linalg.norm(H['calf_l']-H['foot_l']))/(np.linalg.norm(b['off'][ix['ltibia']])+np.linalg.norm(b['off'][ix['lfoot']]))
v = np.linalg.norm(np.gradient(g1(root[:, [0, 2]]*sc, 4, axis=0), axis=0), axis=1)*fps; print('ti le', round(sc, 4), 'fps', fps, 'van toc', v[::fps//2].round(2)); yen = np.flatnonzero(v < .06); a0, a1 = yen[0], yen[np.r_[np.diff(yen) > 1, True].argmax()]; print('doan dung', a0, a1)
G = {}                                                                                      # xoay the gioi, da bo huong di
for k, m in MAP.items():
    Q = F*R[ix[m]]
    if k in DIR: d1, d2 = u(H[DIR[k][0]]-H[k]), u(b['off'][ix[DIR[k][1]]]); c = np.cross(d1, d2); A = Ro.from_rotvec(u(c)*np.arctan2(np.linalg.norm(c), d1@d2)) if np.linalg.norm(c) > 1e-6 else Ro.identity(); G[k] = Q*A
    else: G[k] = Q*Q[a0+5:a1-5].mean().inv()                                                 # than, dau, ban chan: lay tu the dung lam goc
loc = {k: (G[par[k]].inv()*G[k] if par[k] in G else G[k]) for k in G}; fr = F.apply(root)
toe = {s: P[:, ix[c+'toes']] for s, c in (('l', 'l'), ('r', 'r'))}
def cham(s): vt = np.linalg.norm(np.gradient(g1(toe[s], 1, axis=0), axis=0), axis=1)*fps*sc; return vt < .35
C = {s: cham(s) for s in 'lr'}
# mot chu ky di: tu luc chan trai cham dat den lan cham sau, o doan toc do deu
on = [i for i in range(1, n) if C['l'][i] and not C['l'][i-1] and v[i] > .8*np.percentile(v, 90)]; print('cham trai', on, np.diff(on))
Vq = lambda i: np.concatenate([loc[k][i].as_quat()*np.sign(loc[k][i].as_quat()[3]) for k in loc]); best = min(((np.linalg.norm(Vq(i)-Vq(j)), i, j) for i in range(on[0], n-1) for j in range(i+int(.8*fps), min(n-1, i+int(1.5*fps))) if v[i:j].min() > .75*np.percentile(v, 90)), key=lambda t: t[0]); e, i0, i1 = best; print('chu ky', i0, i1, 'lech noi', round(e, 3), 'giay', round((i1-i0)/fps, 2))
N = 48; t = np.linspace(i0, i1, N+1)[:-1]
def lap(q):
    """noi vong: rai deu sai lech dau cuoi"""
    S = Slerp(np.arange(n), q); X = S(t); D = (S([i1])[0].inv()*S([i0])[0]).as_rotvec(); return X*Ro.from_rotvec(np.outer(np.linspace(0, 1, N, endpoint=False)-.5, D))
qs = lambda r: (lambda q: q*np.where(np.sum(q*q[:1], 1, keepdims=True) < 0, -1, 1))(r.as_quat()).round(4).tolist()
L_ = np.linalg.norm((root[i1]-root[i0])[[0, 2]])*sc; hy = np.interp(t, np.arange(n), root[:, 1])*sc; tb = np.median(root[a0+5:a1-5, 1])*sc; hx = np.interp(t, np.arange(n), g1(fr[:, 0], 1)); hx = (hx-np.linspace(hx[0], np.interp(i1, np.arange(n), fr[:, 0]), N+1)[:-1]); hx = (hx-hx.mean())*sc
ct = {s: (np.interp(t, np.arange(n), C[s].astype(float)) > .5) for s in 'lr'}
M = min(fps*5, a1-a0-10); i_ = np.r_[a0+5:a0+5+M]; i_ = np.r_[i_, i_[-2:0:-1]]
out = dict(nguon='CMU mocap 82_08; The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.', fps=fps, dung={k: qs(loc[k][i_]) for k in loc}, dung_y=((root[i_, 1]*sc-tb).round(4)).tolist(), di={k: qs(lap(loc[k])) for k in loc}, di_y=(hy-tb).round(4).tolist(), di_x=hx.round(4).tolist(), sai=round(float(L_), 4), chu_ky=round((i1-i0)/fps, 4), cham={s: ct[s].astype(int).tolist() for s in 'lr'}, H={k: H[k].round(5).tolist() for k in H}, cha=par)
json.dump(out, open(sys.argv[3], 'w'), separators=(',', ':')); print('sai chan 1 chu ky m', out['sai'], 'toc do', round(out['sai']/out['chu_ky'], 2), 'cham l', ''.join(map(str, out['cham']['l'])), 'r', ''.join(map(str, out['cham']['r'])), 'y', (min(out['di_y']), max(out['di_y'])))
