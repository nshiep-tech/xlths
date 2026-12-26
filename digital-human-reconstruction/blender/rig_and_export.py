"""Stage 7: 17-bone humanoid armature, skin weights, a 4 s idle clip and an arm/knee test clip, GLB export.
Usage: rig_and_export.py STATIC.glb JOINTS.json OUT.glb [--test-render DIR]"""
import argparse, json, math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Quaternion
ap = argparse.ArgumentParser(); ap.add_argument("glb"); ap.add_argument("joints"); ap.add_argument("out"); ap.add_argument("--test-render")
ap.add_argument("--armpit", type=float, default=.745)
a = ap.parse_args(); J = {k: Vector((v[0], -v[2], v[1])) for k, v in json.loads(Path(a.joints).read_text()).items()}
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(Path(a.glb).resolve()))
ob = next(o for o in bpy.context.scene.objects if o.type == "MESH"); bpy.context.view_layer.objects.active = ob
W = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = W
bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
arm = bpy.data.objects.new("Armature", bpy.data.armatures.new("Armature")); bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
B = [("Hips", "hips", "spine", None), ("Spine", "spine", "chest", "Hips"), ("Chest", "chest", "neck", "Spine"), ("Neck", "neck", "head", "Chest"), ("Head", "head", "head_top", "Neck")]
for s, n in (("L", "Left"), ("R", "Right")):
    B += [(n+"UpperArm", "shoulder_"+s, "elbow_"+s, "Chest"), (n+"LowerArm", "elbow_"+s, "wrist_"+s, n+"UpperArm"), (n+"Hand", "wrist_"+s, "hand_"+s, n+"LowerArm"),
          (n+"UpperLeg", "hip_"+s, "knee_"+s, "Hips"), (n+"LowerLeg", "knee_"+s, "ankle_"+s, n+"UpperLeg"), (n+"Foot", "ankle_"+s, "toe_"+s, n+"LowerLeg")]
for name, h, t, p in B:
    b = arm.data.edit_bones.new(name); b.head, b.tail = J[h], J[t]
    if p: b.parent = arm.data.edit_bones[p]
bpy.ops.object.mode_set(mode="OBJECT")
# Weights: UV seams split vertices, which breaks Blender's heat solver, so solve on the welded surface:
# geodesic distance along mesh edges from each bone's own surface patch, which stops hand weights leaking to the thigh.
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
co = np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
_, first, inv = np.unique(np.round(co, 6), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); P = co[first]
e = np.empty(len(ob.data.edges)*2, int); ob.data.edges.foreach_get("vertices", e); e = inv[e.reshape(-1, 2)]; e = e[e[:, 0] != e[:, 1]]
L = np.linalg.norm(P[e[:, 0]]-P[e[:, 1]], axis=1)+1e-7; G = coo_matrix((L, (e[:, 0], e[:, 1])), shape=(len(P),)*2).tocsr()
D = np.zeros((len(P), len(B)))
for k, (name, h, t, _) in enumerate(B):
    A, Z = np.array(J[h]), np.array(J[t]); d = Z-A; u = np.clip((P-A)@d/(d@d), 0, 1); D[:, k] = np.linalg.norm(P-(A+u[:, None]*d), axis=1)
# The generator fused hands to thighs. Label each vertex by nearest limb surface, cut faces that bridge arm and body below the armpit.
rad = np.array([.035 if "Arm" in b[0] else .028 if "Hand" in b[0] else .055 if "Leg" in b[0] else .04 if "Foot" in b[0] else .075 for b in B])
isarm = np.array(["Arm" in b[0] or "Hand" in b[0] for b in B]); low = P[:, 2] < a.armpit
varm = (D/rad)[:, isarm].min(1) < (D/rad)[:, ~isarm].min(1)
bad = low[e].any(1) & (varm[e[:, 0]] != varm[e[:, 1]])
L = L[~bad]; ec = e[~bad]; G = coo_matrix((L, (ec[:, 0], ec[:, 1])), shape=(len(P),)*2).tocsr()
nf = len(ob.data.polygons); fv = np.empty(nf*3, int); ob.data.polygons.foreach_get("vertices", fv); fv = inv[fv.reshape(-1, 3)]
cutf = np.where(low[fv].any(1) & (varm[fv].any(1) != varm[fv].all(1)))[0]
import bmesh
bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[int(i)] for i in cutf], context="FACES_ONLY"); bm.to_mesh(ob.data); bm.free()
print("bridge faces cut:", len(cutf), "of", nf)
ban = low[:, None] & np.where(isarm[None], ~varm[:, None], varm[:, None]); D = np.where(ban, 1e3, D)
own = D.argmin(1); Ge = np.full_like(D, 1e3)
for k in range(len(B)):
    s = np.where((own == k) & (D[:, k] < np.percentile(D[own == k, k], 60)+1e-9))[0]
    if len(s): Ge[:, k] = np.minimum(dijkstra(G, directed=False, indices=s, min_only=True), 1e3)
wgt = np.exp(-((D-D.min(1, keepdims=True))/.012)-np.minimum(Ge/.03, 60)); wgt /= wgt.sum(1, keepdims=True)
Gn = G.copy(); Gn.data[:] = 1; Gn = Gn+Gn.T; Gn.data[:] = 1; deg = np.asarray(Gn.sum(1)).ravel()+1e-9
for _ in range(25): wgt = .5*wgt+.5*(Gn@wgt)/deg[:, None]; wgt[ban] = 0; wgt /= wgt.sum(1, keepdims=True)
top = np.argsort(-wgt, 1)[:, :4]; keep = np.zeros_like(wgt); np.put_along_axis(keep, top, np.take_along_axis(wgt, top, 1), 1); wgt = keep/keep.sum(1, keepdims=True)
full = wgt[inv]
for k, (name, *_ ) in enumerate(B):
    g = ob.vertex_groups.new(name=name)
    for i in np.where(full[:, k] > .004)[0]: g.add([int(i)], float(full[i, k]), "REPLACE")
# Cap the openings left by the cut: join each rim edge to the middle of the rim at that height, flat colour taken from the rim.
E3 = np.r_[fv[cutf][:, [0, 1]], fv[cutf][:, [1, 2]], fv[cutf][:, [2, 0]]]; kept = np.delete(fv, cutf, 0)
have = {(int(x), int(y)) for t in kept for x, y in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
rim = [(int(x), int(y)) for x, y in E3 if (int(y), int(x)) in have and varm[x] == varm[y]]   # edges of the hole, one side only
uvs = np.empty(len(ob.data.loops)*2); ob.data.uv_layers.active.data.foreach_get("uv", uvs); uvs = uvs.reshape(-1, 2)
lv = np.empty(len(ob.data.loops), int); ob.data.loops.foreach_get("vertex_index", lv); vuv = np.zeros((len(P), 2)); vuv[inv[lv]] = uvs
cv, cf, cu, cw = [], [], [], []
zone = (P[:, 0] > 0).astype(int)*2+varm                     # left/right x arm/body: never bridge between zones
rv = np.unique(rim)
def spine(v):
    """Middle of this zone's rim at the height of v, smooth in height so neighbouring caps share an edge."""
    k = np.exp(-((P[rv, 2]-P[v, 2])/.008)**2)*(zone[rv] == zone[v])+1e-12*(zone[rv] == zone[v]); k /= k.sum()
    q = k@P[rv]; q[2] = P[v, 2]; w = k@wgt[rv]; return q, w/w.sum()
sp = {v: spine(v) for v in rv}
for x, y in rim:
    n = len(cv); cv += [P[x], P[y], sp[y][0], sp[x][0]]; cw += [wgt[x], wgt[y], sp[y][1], sp[x][1]]
    cf += [(n, n+1, n+2), (n, n+2, n+3)]; cu += [vuv[x]]*6
if cf:
    me = bpy.data.meshes.new("cap"); me.from_pydata([tuple(map(float, v)) for v in cv], [], cf); me.uv_layers.new(name=ob.data.uv_layers.active.name)
    me.uv_layers[0].data.foreach_set("uv", np.array(cu).ravel()); me.materials.append(ob.data.materials[0]); cap = bpy.data.objects.new("cap", me); bpy.context.collection.objects.link(cap)
    for k, (name, *_) in enumerate(B):
        g = cap.vertex_groups.new(name=name)
        for i, w in enumerate(cw):
            if w[k] > .004: g.add([i], float(w[k]), "REPLACE")
    bpy.ops.object.select_all(action="DESELECT"); cap.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.join()
print("cap faces:", len(cf))
ob.parent = arm; md = ob.modifiers.new("Armature", "ARMATURE"); md.object = arm
sc = bpy.context.scene; sc.render.fps = 30; pb = arm.pose.bones
def turn(bone, axis, deg):
    r = pb[bone].bone.matrix_local.to_3x3().to_quaternion(); q = Quaternion(axis, math.radians(deg)); pb[bone].rotation_quaternion = r.inverted() @ q @ r
def key(f): 
    for b in pb: b.keyframe_insert("rotation_quaternion", frame=f)
def reset():
    for b in pb: b.rotation_mode = "QUATERNION"; b.rotation_quaternion = (1, 0, 0, 0)
arm.animation_data_create()
def clip(name, frames):
    act = bpy.data.actions.new(name); arm.animation_data.action = act
    for f, pose in frames:
        reset()
        for b, ax, d in pose: turn(b, ax, d)
        key(f)
    t = arm.animation_data.nla_tracks.new(); t.name = name; st = t.strips.new(name, 1, act); arm.animation_data.action = None; t.mute = True
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
idle = lambda s: [("Chest", X, -1.2*s), ("Head", Z, 5*s), ("Neck", X, 1*s), ("LeftUpperArm", Y, -2-1.5*s), ("RightUpperArm", Y, 2+1.5*s)]
clip("Idle", [(1, idle(0)), (31, idle(1)), (61, idle(0)), (91, idle(-1)), (121, idle(0))])
mv = [("LeftUpperArm", Y, -50), ("RightUpperArm", Y, 50), ("RightLowerArm", Y, 25), ("LeftUpperLeg", X, -35), ("LeftLowerLeg", X, 45), ("Head", Z, 20)]
clip("RigTest", [(1, []), (31, mv), (61, [])])
reset()
if a.test_render:
    for b, ax, d in mv: turn(b, ax, d)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    po = bpy.data.objects.new("posed", me); bpy.context.collection.objects.link(po); bpy.ops.object.select_all(action="DESELECT"); po.select_set(True)
    Path(a.test_render).mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(Path(a.test_render).resolve()/"posed.glb"), use_selection=True); bpy.data.objects.remove(po); reset()
for t in arm.animation_data.nla_tracks: t.mute = False
bpy.ops.export_scene.gltf(filepath=str(Path(a.out).resolve()), export_animations=True, export_animation_mode="NLA_TRACKS", export_image_format="JPEG", export_jpeg_quality=90)
print("rigged", len(B), "bones", len(co), "verts", round(Path(a.out).stat().st_size/1e6, 2), "MB")
