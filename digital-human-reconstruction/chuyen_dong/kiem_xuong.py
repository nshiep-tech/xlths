"""Giai doan 1: kiem tra xuong, trong so da va do bien dang cua viewer_nguoi/nguoi.glb. Chi doc, khong sua mo hinh.
   python chuyen_dong/kiem_xuong.py [glb] [ra.json]"""
import sys, json, struct, numpy as np
p = sys.argv[1] if len(sys.argv) > 1 else 'viewer_nguoi/nguoi.glb'
b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20+n]); B = b[28+n:]
CT = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; k = NC[a['type']]
    return np.frombuffer(B, '<'+CT[a['componentType']], a['count']*k, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, k)
sk = J['skins'][0]; jt = sk['joints']; nm = [J['nodes'][i]['name'] for i in jt]; ix = {k: i for i, k in enumerate(nm)}
par = {c: i for i, x in enumerate(J['nodes']) for c in x.get('children', [])}; pj = [jt.index(par[i]) if par.get(i) in jt else -1 for i in jt]
IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); R0 = np.linalg.inv(IB); H = R0[:, :3, 3]
out = dict(xuong=len(jt), goc=[nm[i] for i in range(len(jt)) if pj[i] < 0], xoay_nghi_lech=float(np.abs(R0[:, :3, :3]-np.eye(3)).max()), clip=len(J.get('animations', [])), cay={nm[i]: nm[pj[i]] if pj[i] >= 0 else None for i in range(len(jt))})
Vs, Ws, Ts, names, o = [], [], [], [], 0; out['luoi'] = {}
for nd in J['nodes']:
    if 'mesh' not in nd: continue
    me = J['meshes'][nd['mesh']]; q = me['primitives'][0]; A = q['attributes']; V = acc(A['POSITION']).astype(float); T = acc(q['indices']).reshape(-1, 3).astype(int)
    if 'JOINTS_0' not in A: out['luoi'][me['name']] = 'khong gan xuong'; continue
    j, w = acc(A['JOINTS_0']).astype(int), acc(A['WEIGHTS_0']).astype(float); w = w/(255 if w.max() > 1.5 else 1); W = np.zeros((len(V), len(jt))); np.add.at(W, (np.arange(len(V))[:, None], j), w)
    out['luoi'][me['name']] = dict(dinh=len(V), tam_giac=len(T), tong_trong_so_lech=float(np.abs(w.sum(1)-1).max()), anh_huong_tb=round(float((w > 1e-3).sum(1).mean()), 2), bieu_cam=len(q.get('targets', []))); Vs.append(V); Ws.append(W); Ts.append(T+o); names += [me['name']]*len(T); o += len(V)
V, W, T, names = np.vstack(Vs), np.vstack(Ws), np.vstack(Ts), np.array(names)
out['xuong_khong_keo_luoi'] = [nm[i] for i in range(len(jt)) if W[:, i].max() < .05]
L = lambda a, c: round(float(np.linalg.norm(H[ix[a]]-H[ix[c]]))*100, 1)
out['so_do_cm'] = dict(cao=round(float(np.ptp(V[:, 1]))*100, 1), dui=L('thigh_l', 'calf_l'), cang_chan=L('calf_l', 'foot_l'), canh_tay=L('upperarm_l', 'lowerarm_l'), cang_tay=L('lowerarm_l', 'hand_l'), co_tay_den_goc_ngon=L('hand_l', 'middle_01_l'), hong_cao=round(float(H[ix['thigh_l']][1]-V[:, 1].min())*100, 1), vai_cao=round(float(H[ix['upperarm_l']][1]-V[:, 1].min())*100, 1))
mir = max(float(np.linalg.norm(H[ix[k]]*[-1, 1, 1]-H[ix[k[:-1]+'r']])) for k in nm if k.endswith('_l')); out['lech_doi_xung_mm'] = round(mir*1e3, 2)
def rx(ax, d):
    a = np.radians(d); u = np.array(ax, float); u /= np.linalg.norm(u); K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def slerp_nua(R, f=.5):
    a = np.arccos(np.clip((np.trace(R)-1)/2, -1, 1))
    if a < 1e-6: return np.eye(3), 0.
    return rx([R[2, 1]-R[1, 2], R[0, 2]-R[2, 0], R[1, 0]-R[0, 1]], np.degrees(a)*f), a
def dan(rot):
    """xuong phu: nua goc, no nhe theo goc gap; xuong van theo truc cang tay (giong xuong.js)"""
    r = dict(rot)
    for k in nm:
        if '_half' in k:
            h, a = slerp_nua(rot.get(k.replace('_half', ''), np.eye(3))); r[k] = h*(1+NO*(1/np.cos(a/4)-1))
        if '_twist' in k and k.replace('lowerarm_twist', 'hand') in rot: r[k] = slerp_nua(rot[k.replace('lowerarm_twist', 'hand')], .5)[0] if 'van' in rot else r.get(k, np.eye(3))
    return r
NO = 1.0
def pose(rot):
    rot = dan(rot)
    M = [None]*len(jt)
    def g(i):
        if M[i] is None:
            m = np.eye(4); q = pj[i]; m[:3, 3] = H[i]-(H[q] if q >= 0 else 0); m[:3, :3] = rot.get(nm[i], np.eye(3)); M[i] = m if q < 0 else g(q)@m
        return M[i]
    G = np.stack([g(i) for i in range(len(jt))])@IB; Vh = np.c_[V, np.ones(len(V))]; o_ = np.zeros((len(V), 3))
    for i in range(len(jt)): o_ += W[:, i:i+1]*(Vh@G[i, :3].T)
    return o_, np.stack(M)[:, :3, 3]
tv = names == 'than'; TB = T[tv]
def area(X): return np.linalg.norm(np.cross(X[TB[:, 1]]-X[TB[:, 0]], X[TB[:, 2]]-X[TB[:, 0]]), axis=1)
def day(X, P, a, c):
    """do day chi quanh khop: phan vi 80 khoang cach toi khop cua cac dinh o dai +-1.5 cm quanh no (tinh theo tu the nghi)"""
    s = np.abs((V-H[ix[a]])@((H[ix[c]]-H[ix[a]])/np.linalg.norm(H[ix[c]]-H[ix[a]]))) < .012; s &= np.linalg.norm(V-H[ix[a]], axis=1) < .11; return s, float(np.percentile(np.linalg.norm(X[s]-P[ix[a]], axis=1), 50))
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
TEST = [('Co', 'neck_01', 'head', X, 35), ('Dau quay', 'head', 'neck_01', Y, 60), ('Lung cui', 'spine_02', 'spine_03', X, 30), ('Vai dang 90', 'upperarm_l', 'lowerarm_l', Z, 90-24), ('Vai dang 150', 'upperarm_l', 'lowerarm_l', Z, 150-24), ('Vai dua truoc 90', 'upperarm_l', 'lowerarm_l', X, -90), ('Khuyu 90', 'lowerarm_l', 'hand_l', X, -90), ('Khuyu 140', 'lowerarm_l', 'hand_l', X, -140), ('Co tay gap 60', 'hand_l', 'middle_01_l', Z, -60), ('Cang tay van 80', 'hand_l', 'middle_01_l', Y, 80), ('Hong gap 90', 'thigh_l', 'calf_l', X, -90), ('Hong gap 120', 'thigh_l', 'calf_l', X, -120), ('Goi gap 90', 'calf_l', 'foot_l', X, 90), ('Goi gap 130', 'calf_l', 'foot_l', X, 130), ('Co chan', 'foot_l', 'ball_l', X, -25)]
A0 = area(V); _, P0 = pose({}); out['tu_the_nghi_lech_mm'] = float(np.abs(pose({})[0]-V).max()*1e3); out['bien_dang'] = []
for t, k, c, ax, d in TEST:
    Q, P = pose({k: rx(ax, d), **({'van': 1} if 'van' in t else {})}); s, r1 = day(Q, P, k, c); _, r0 = day(V, P0, k, c); f = np.isin(TB, np.flatnonzero(np.linalg.norm(V-H[ix[k]], axis=1) < .13)).any(1); a = (area(Q)/np.maximum(A0, 1e-10))[f]
    out['bien_dang'].append(dict(khop=t, do_=d, giu_be_day=round(r1/r0, 2), dien_tich_p1=round(float(np.percentile(a, 1)), 2), dien_tich_p99=round(float(np.percentile(a, 99)), 2)) if f.any() else dict(khop=t, do_=d, giu_be_day=round(r1/r0, 2)))
if len(sys.argv) > 2: json.dump(out, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
for k, v in out.items():
    if k == 'bien_dang': [print(x) for x in v]
    elif k != 'cay': print(k, v)
print({k: v for k, v in out['cay'].items() if not any(f in k for f in ('index', 'middle', 'ring', 'pinky', 'thumb')) and not k.endswith('_r')})
