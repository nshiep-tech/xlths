// Toc mem theo chuyen dong: 12 lon toc x 6 xuong (chuyen_dong/xuong_toc.py) chay bang @pixiv/three-vrm-springbone (MIT).
// Dung: const toc = await taoToc(T, canh, { ti, doi, tam }); moi khung hinh, sau khi dat tu the: toc.chay(giay)
import { VRMSpringBoneManager, VRMSpringBoneJoint, VRMSpringBoneCollider, VRMSpringBoneColliderShapeSphere, VRMSpringBoneColliderShapeCapsule, VRMSpringBoneLimitCone } from '@pixiv/three-vrm-springbone';
export function taoToc(T, canh, { ti = 1, doi = [0, 0, 0], tam = null, gio = 1 } = {}) {
  const B = {}; canh.updateMatrixWorld(true); canh.traverse(o => { if (o.isBone) B[o.name] = o; }); const dau = B.head; if (!dau || !B.toc_0_0) return { chay() {}, dat() {}, xuong: 0 };
  const w = p => new T.Vector3(...p).multiplyScalar(ti).add(new T.Vector3(...doi)), nghi = []; for (const k in B) if (/^toc_\d+_[2-5]$/.test(k)) nghi.push(B[k].getWorldPosition(new T.Vector3()));
  // vat can: so mat, ham, co. Ban kinh tu thu lai de toc luc dung yen khong bi day
  const can = [[[0, .035, .02], null, .082], [[0, -.035, .04], null, .062], [[0, -.16, -.01], [0, -.07, -.005], .058]].map(([a, b, r]) => {
    const A = w(a), C = b && w(b), d = new T.Vector3(), l = new T.Line3(A, C || A); let m = r * ti; for (const p of nghi) { C ? l.closestPointToPoint(p, true, d) : d.copy(A); m = Math.min(m, d.distanceTo(p) - .003); }
    const o = new VRMSpringBoneCollider(C ? new VRMSpringBoneColliderShapeCapsule({ offset: new T.Vector3(), tail: dau.worldToLocal(C.clone()).sub(dau.worldToLocal(A.clone())), radius: m }) : new VRMSpringBoneColliderShapeSphere({ radius: m })); o.position.copy(dau.worldToLocal(A.clone())); dau.add(o); return o; });
  // khung theo dau co tre: chay deu thi toc khong bi keo le, chi dua khi tang giam toc hoac quay dau
  const khung = new T.Object3D(), vd = new T.Vector3(), qd = new T.Quaternion(), qc = new T.Quaternion(); (tam || canh.parent || canh).add(khung); const theo = k => { dau.getWorldPosition(vd); khung.parent.worldToLocal(vd); dau.getWorldQuaternion(qd).premultiply(khung.parent.getWorldQuaternion(qc).invert()); khung.position.lerp(vd, k[0]); khung.quaternion.slerp(qd, k[1]); khung.updateMatrixWorld(true); }; theo([1, 1]);
  const M = new VRMSpringBoneManager(), J = [], nhom = [{ colliders: can }];
  for (let c = 0; B[`toc_${c}_0`]; c++) for (let j = 0; j < 5; j++) { const a = B[`toc_${c}_${j}`], b = B[`toc_${c}_${j + 1}`], l = b.position.length() * ti, cung = l * [11, 6.5, 4.6, 3.6, 3][j] * (1 + .12 * Math.sin(c * 2.4)), s = new VRMSpringBoneJoint(a, b, { hitRadius: .002, stiffness: cung, dragForce: .42, gravityPower: 1 }, j > 1 ? nhom : []);
    s.center = khung; s.limit = new VRMSpringBoneLimitCone({ angle: [6, 13, 18, 20, 22][j] * Math.PI / 180 }); s._k = cung; s._c = c; s._j = j; M.addJoint(s); J.push(s); }
  canh.updateMatrixWorld(true); if (tam) tam.updateMatrixWorld(true); M.setInitState();
  const q0 = dau.getWorldQuaternion(new T.Quaternion()).invert(), q = new T.Quaternion(), g = new T.Vector3(), H = 1 / 60; let du = 0, t = 0;
  // trong luc: chi phan doi khac di khi dau nghieng, nen dung yen thi giu dung dang toc trong anh; them gio rat nhe
  const buoc = () => { t += H; theo([.85, .2]); dau.getWorldQuaternion(q).multiply(q0); g.set(0, 1, 0).applyQuaternion(q); g.y -= 1; const s = Math.sin(t * 1.3) * .6 + Math.sin(t * 2.17 + 1) * .4;
    for (const j of J) { const p = t * 1.7 + j._c * .9 - j._j * .35, a = gio * .05 * (.6 + .4 * s) * (j._j / 4); j.settings.gravityDir.set(g.x * .24 + Math.sin(p) * a, g.y * .24, g.z * .24 + Math.cos(p * .8) * a).multiplyScalar(j._k); } M.update(H); };
  return { xuong: J.length, chay(dt) { du += Math.min(dt, .1); canh.updateMatrixWorld(true); if (tam) tam.updateMatrixWorld(true); while (du >= H) { buoc(); du -= H; } }, dat() { theo([1, 1]); M.reset(); du = 0; } };
}
