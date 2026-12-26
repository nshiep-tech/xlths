"""Than nen MPFB2 (CC0): luoi, xuong game_engine, trong so, cac huong bien dang dang nguoi -> npz."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 't1_face'))
import bpy, numpy as np, base
H, T, P = base.start(); h = H.create_human()
def macro(**v):
    for k, x in v.items(): P.set_value(k, x, entity_reference=h)
    T.reapply_macro_details(h); return base.coords(h)
f = dict(gender=0., age=.45, african=0., asian=1., caucasian=0., muscle=.5, weight=.5, height=.5, proportions=.7, cupsize=.55, firmness=.7)
B = macro(**f); D, N = [], []
for k, lo, hi in (('weight', .2, .8), ('muscle', .2, .8), ('height', .3, .7), ('proportions', .3, 1.), ('cupsize', .3, .9), ('firmness', .3, 1.), ('caucasian', 0, 1.)):
    for x in (lo, hi):
        if x == f[k]: continue
        D.append(macro(**{**f, k: x})-B); N.append(f'{k}_{x}')
macro(**f)
n0 = len(h.data.vertices); rig = H.add_builtin_rig(h, 'game_engine'); names = [b.name for b in rig.data.bones]
head = np.array([list(rig.matrix_world @ b.head_local) for b in rig.data.bones]); tail = np.array([list(rig.matrix_world @ b.tail_local) for b in rig.data.bones]); par = [names.index(b.parent.name) if b.parent else -1 for b in rig.data.bones]
vg = {g.index: g.name for g in h.vertex_groups}; W = np.zeros((n0, len(names)), np.float32); body = np.zeros(n0, bool)
for v in h.data.vertices:
    for g in v.groups:
        k = vg[g.group]
        if k in names: W[v.index, names.index(k)] = g.weight
        if k == 'body': body[v.index] = True
F = np.array([list(p.vertices) if len(p.vertices) == 4 else list(p.vertices)+[p.vertices[-1]] for p in h.data.polygons]); uvl = h.data.uv_layers[0].data; UV = np.zeros((len(F), 4, 2))
for i, p in enumerate(h.data.polygons):
    for j in range(4): UV[i, j] = uvl[p.loop_indices[min(j, len(p.loop_indices)-1)]].uv
print('ti le', h.scale[:], rig.scale[:], 'dinh', n0, 'body', body.sum(), 'cao', np.ptp(B[body, 2])); print(list(zip(names, par, head.round(2).tolist())))
np.savez_compressed(sys.argv[1], B=B, D=np.array(D, np.float32), N=N, F=F, UV=UV, body=body, W=W, names=names, par=par, head=head, tail=tail)
