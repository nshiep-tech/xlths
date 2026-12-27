"""Gan xuong cho lon toc roi (mesh 'soi') de toc dung dua theo chuyen dong. Chay cuoi cung, dung cho ca dau.glb va nguoi.glb.
   python chuyen_dong/xuong_toc.py vao.glb ra.glb
   Moi lon co mot chuoi 6 xuong toc_<lon>_<doan>, goc gan vao xuong dau. Trang xem cho chuoi nay chay bang @pixiv/three-vrm-springbone (MIT), xem viewer_dau/toc.js."""
import sys, json, struct, numpy as np
NJ, NS = 6, 18; SO = [16, 10, 8, 2]*2                       # so doan xuong, so vong moi soi, so soi moi nhom (bake.py: soi())
b = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20+n]); B = bytearray(b[28+n:])
CT = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; return np.frombuffer(bytes(B), CT[a['componentType']], a['count']*NC[a['type']], v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(a['count'], -1).copy()
def add(X, ty, ct):
    B.extend(b'\0'*(-len(B) % 4)); d = X.astype(CT[ct]).tobytes(); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(d))); B.extend(d); J['accessors'].append(dict(bufferView=len(J['bufferViews'])-1, componentType=ct, count=len(X), type=ty)); return len(J['accessors'])-1
assert not any(k.get('name', '').startswith('toc_') for k in J['nodes']), 'da co xuong toc'
nd = next(k for k in J['nodes'] if 'mesh' in k and J['meshes'][k['mesh']]['name'] == 'soi'); at = J['meshes'][nd['mesh']]['primitives'][0]['attributes']; P = acc(at['POSITION']).astype(float); assert len(P) == sum(SO)*NS*4, len(P)
C = P.reshape(sum(SO), NS, 4, 3).mean(2); nhom = np.repeat(np.arange(8), SO); chuoi = np.zeros(len(C), int); c0 = 0
for g in range(8):                                           # nhom lon tach thanh hai chuoi theo ben trong / ngoai de dua khac nhau
    i = np.where(nhom == g)[0]
    if len(i) >= 10: x = C[i][:, 4:12, 0].mean(1); chuoi[i] = c0+(x > np.median(x)); c0 += 2
    else: chuoi[i] = c0; c0 += 1
if 'skins' not in J:                                         # tep rieng phan dau: them khop co de dau quay duoc, vai dung yen
    k = len(J['nodes']); tru = np.array([0, -.075, -.005]); TM = {}; [TM.__setitem__(x['name'], (lambda p_: (p_.min(0)+p_.max(0))/2)(acc(J['meshes'][x['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float))) for x in J['nodes'] if x['name'].startswith('mat_cau')]; mc = sorted(TM, key=lambda n_: -TM[n_][0]); J['nodes'] += [dict(name='than', children=[k+1]), dict(name='head', translation=tru.tolist(), children=[k+2, k+3])]+[dict(name=n_, translation=(TM[q_]-tru).tolist()) for n_, q_ in zip(('eye_l', 'eye_r'), mc)]; J['scenes'][0]['nodes'].append(k); I = np.eye(4); I[3, :3] = -tru; J['skins'] = [dict(joints=[k, k+1, k+2, k+3], inverseBindMatrices=add(np.vstack([np.eye(4).ravel(), I.ravel()]+[np.r_[np.eye(4).ravel()[:12], -TM[q_], 1] for q_ in mc]), 'MAT4', 5126))]
    for x in J['nodes'][:k]:
        a = J['meshes'][x['mesh']]['primitives'][0]['attributes']; y = acc(a['POSITION'])[:, 1]; t = np.clip((y+.135)/.075, 0, 1); t = t*t*(3-2*t) if x['name'] in ('mat', 'gay') else np.ones(len(y)); x['skin'] = 0; a['JOINTS_0'] = add(np.tile([0, 2+mc.index(x['name']) if x['name'] in mc else 1, 0, 0], (len(y), 1)), 'VEC4', 5123); a['WEIGHTS_0'] = add(np.c_[1-t, t, t*0, t*0], 'VEC4', 5126)
sk = J['skins'][nd.get('skin', 0)]; nd['skin'] = 0; ten = [J['nodes'][i]['name'] for i in sk['joints']]; h = ten.index('head'); M = acc(sk['inverseBindMatrices']); Mh = M[h].reshape(4, 4).T.astype(float); jo = np.zeros((len(P), 4), int); we = np.zeros((len(P), 4)); them = []
for c in range(c0):
    i = np.where(chuoi == c)[0]; L = np.linalg.norm(np.diff(C[i], axis=1), axis=2).cumsum(1); L = np.c_[np.zeros(len(i)), L]; Lm = L[:, -1].max(); s = np.linspace(0, 1, NJ)**.9*Lm; tam = np.array([np.mean([[np.interp(min(q, L[k, -1]), L[k], C[i[k], :, j]) for j in range(3)] for k in range(len(i))], 0) for q in s])
    k0 = len(sk['joints']); cha = sk['joints'][h]
    for j in range(NJ):
        J['nodes'].append(dict(name=f'toc_{c}_{j}', translation=((Mh@np.r_[tam[j], 1])[:3] if j == 0 else Mh[:3, :3]@(tam[j]-tam[j-1])).tolist())); q = len(J['nodes'])-1; J['nodes'][cha].setdefault('children', []).append(q); cha = q; sk['joints'].append(q); T = Mh.copy(); T[:3, 3] -= (Mh@np.r_[tam[j], 1])[:3]; them.append(T.T.ravel())
    for k in range(len(i)):                                  # dinh giua xuong j va j+1: chia trong so tuyen tinh, goc theo xuong dau
        u = np.interp(L[k], s, np.arange(NJ))-.5; a = np.floor(u).astype(int); f = u-a; v = np.arange(i[k]*NS*4, (i[k]+1)*NS*4).reshape(NS, 4); jo[v, 0] = np.where(a < 0, h, k0+np.clip(a, 0, NJ-1))[:, None]; jo[v, 1] = (k0+np.clip(a+1, 0, NJ-1))[:, None]; we[v, 0] = (1-f)[:, None]; we[v, 1] = f[:, None]
sk['inverseBindMatrices'] = add(np.vstack([M, them]), 'MAT4', 5126); at['JOINTS_0'] = add(jo, 'VEC4', 5123); at['WEIGHTS_0'] = add(we, 'VEC4', 5126)
# hinh bieu cam: chi ghi dinh co dich chuyen (sparse), bo du lieu khong con dung
goc = bytes(B); cu, B = J['bufferViews'], bytearray(); J['bufferViews'] = []; thua = {t['POSITION'] for m in J['meshes'] for p in m['primitives'] for t in p.get('targets', [])}
def cat(d): B.extend(b'\0'*(-len(B) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(d))); B.extend(d); return len(J['bufferViews'])-1
doi = {}
def chep(i):
    if i not in doi: v = cu[i]; o = v.get('byteOffset', 0); doi[i] = cat(goc[o:o+v['byteLength']]); [J['bufferViews'][-1].__setitem__(q_, v[q_]) for q_ in ('byteStride', 'target') if q_ in v]
    return doi[i]
dung = thua | {x for m in J['meshes'] for p in m['primitives'] for x in [*p['attributes'].values(), p['indices']]} | {s['inverseBindMatrices'] for s in J['skins']}
for i, a in enumerate(J['accessors']):
    if i not in dung: a.pop('sparse', None); a.pop('bufferView', None); a.update(count=1); continue
    if i in thua and 'bufferView' in a:
        v = cu[a['bufferView']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); D = np.frombuffer(goc, '<f4', a['count']*3, o).reshape(-1, 3); q_ = np.where(np.abs(D).max(1) > 1.5e-5)[0]; a.pop('bufferView'); a.pop('byteOffset', None)
        if len(q_): a['sparse'] = dict(count=len(q_), indices=dict(bufferView=cat(q_.astype('<u2').tobytes()), componentType=5123), values=dict(bufferView=cat(D[q_].astype('<f4').tobytes())))
        a['min'], a['max'] = (D[q_].min(0).clip(max=0).tolist(), D[q_].max(0).clip(min=0).tolist()) if len(q_) else ([0]*3, [0]*3); continue
    if 'bufferView' in a: a['bufferView'] = chep(a['bufferView'])
    if 'sparse' in a: [a['sparse'][q_].__setitem__('bufferView', chep(a['sparse'][q_]['bufferView'])) for q_ in ('indices', 'values')]
for x in J['images']: x['bufferView'] = chep(x['bufferView'])
B.extend(b'\0'*(-len(B) % 4)); J['buffers'][0]['byteLength'] = len(B); print('MB', round(len(B)/1e6, 1)); j = json.dumps(J).encode(); j += b' '*(-len(j) % 4); open(sys.argv[2], 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(j)+len(B))+struct.pack('<I4s', len(j), b'JSON')+j+struct.pack('<I4s', len(B), b'BIN\0')+bytes(B)); print('xuong toc:', c0, 'lon,', c0*NJ, 'xuong; tong', len(sk['joints']))
