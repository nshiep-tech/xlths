"""Doi chuyen dong vat ly da hoc (qpos MuJoCo) thanh goc xoay xuong cho trang web.  python huan_luyen/ra_web.py viewer_dong/dien.json"""
import sys, json, numpy as np, mujoco
from scipy.spatial.transform import Rotation as Ro
m = mujoco.MjModel.from_xml_path('huan_luyen/nguoi.xml'); J = {m.joint(i).name: (m.joint(i).qposadr[0], m.joint(i).axis) for i in range(1, m.njnt)}; Z = np.load('huan_luyen/ket_qua/chuyen_dong.npz'); w3 = lambda r: Ro.from_quat(r.as_quat()[:, [1, 2, 0, 3]])
CHON = dict(chay='chay_dung', vong='chay_vong', vot='chay_nhay', nhay='nhay_tai_cho'); out = {}
for ten, k in CHON.items():
    Q = Z['co_hoc__'+k].astype(float)
    if ten == 'nhay': n = 240; s = np.array([Q[i:i+n, 2].std() for i in range(0, len(Q)-n, 5)]); i = 5*int(s.argmax()); Q = Q[i:i+n]
    g = Ro.from_quat(Q[:, [4, 5, 6, 3]]); f = g.apply([1, 0, 0]); a0 = np.arctan2(f[0, 1], f[0, 0]); R0 = Ro.from_euler('z', -a0); p = R0.apply(Q[:, :3]-[*Q[0, :2], 0]); E = {'pelvis': R0*g}
    ba = lambda n, tr='yxz': Ro.from_euler('YXZ', np.stack([Q[:, J[n+c][0]] if n+c in J else np.zeros(len(Q)) for c in tr], 1)); mot = lambda n: Ro.from_rotvec(Q[:, J[n][0]][:, None]*J[n][1])
    for n, bs in (('lung', ('spine_01', 'spine_02', 'spine_03')), ('co', ('neck_01', 'head'))):
        for b in bs: E[b] = Ro.from_rotvec(ba(n).as_rotvec()/len(bs))
    for s in ('_l', '_r'): E |= {'upperarm'+s: ba('vai'+s), 'lowerarm'+s: mot('khuyu'+s), 'thigh'+s: ba('hong'+s), 'calf'+s: mot('goi'+s), 'foot'+s: ba('co'+s)}
    out[ten] = dict(p=p[:, [1, 2, 0]].round(4).tolist(), q={b: w3(r).as_quat().round(4).tolist() for b, r in E.items()}); print(ten, len(Q)/30, 's, dich', p[-1].round(1))
json.dump(dict(fps=30, nguon='MuJoCo MJX, hoc tu CMU Mocap (mocap.cs.cmu.edu, NSF EIA-0196217)', dien=out), open(sys.argv[1], 'w'), separators=(',', ':'))
