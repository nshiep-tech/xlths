// Toc mem theo chuyen dong: 12 lon toc x 6 xuong (chuyen_dong/xuong_toc.py) chay bang @pixiv/three-vrm-springbone (MIT).
// Dung: const toc = await taoToc(T, canh, { ti, doi, tam }); moi khung hinh, sau khi dat tu the: toc.chay(giay)
import { VRMSpringBoneManager, VRMSpringBoneJoint, VRMSpringBoneCollider, VRMSpringBoneLimitCone } from '@pixiv/three-vrm-springbone';
const NG = 120, NC = 72, GOC = 2.1, DAY = -.19, DINH = .13;
/** Ban kinh da quanh truc dung cua dau, he toa do xuong dau. cach(p): khoang ho giua diem p va da (m), am la chim trong da */
function truongDa(T, canh, dau) {
  const R = new Float32Array(NG * NC), a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3(), p = new T.Vector3(), M = new T.Matrix4(); let z0 = null, k = 1;
  canh.traverse(o => { if (!o.isSkinnedMesh || !/^(mat|gay)$/.test(o.name)) return; const h = o.skeleton.bones.indexOf(dau); if (h < 0) return; M.multiplyMatrices(o.skeleton.boneInverses[h], o.bindMatrix); const P = o.geometry.attributes.position, I = o.geometry.index.array; z0 ??= .012;
    for (let t = 0; t < I.length; t += 3) { a.fromBufferAttribute(P, I[t]).applyMatrix4(M); b.fromBufferAttribute(P, I[t + 1]).applyMatrix4(M); c.fromBufferAttribute(P, I[t + 2]).applyMatrix4(M); const n = Math.min(12, Math.ceil(Math.max(a.distanceTo(b), b.distanceTo(c), a.distanceTo(c)) / .002)); 
      for (let i = 0; i <= n; i++) for (let j = 0; j <= n - i; j++) { p.copy(a).multiplyScalar(i / n).addScaledVector(b, j / n).addScaledVector(c, 1 - (i + j) / n); const g = Math.round((Math.atan2(p.x, p.z - z0) / GOC + 1) / 2 * (NG - 1)), v = Math.round((p.y - DAY) / (DINH - DAY) * (NC - 1)); if (g < 0 || g >= NG || v < 0 || v >= NC) continue; const q = v * NG + g; R[q] = Math.max(R[q], Math.hypot(p.x, p.z - z0)); } } });
  for (let l = 0; l < 6; l++) { const S = R.slice(); for (let v = 0; v < NC; v++) for (let g = 0; g < NG; g++) if (!S[v * NG + g]) { let m = 0, d = 0; for (const [x, y] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) { const G = g + x, V = v + y, w = G < 0 || G >= NG || V < 0 || V >= NC ? 0 : S[V * NG + G]; if (w) { m += w; d++; } } if (d) R[v * NG + g] = m / d; } }
  // vanh tai nho ra lam lon toc bi hat len: tu truoc tai tro ra sau khong cho ban kinh lon hon
  { const m = Math.round((1.3 / GOC) * (NG - 1) / 2), t = (NG - 1) / 2; for (let v = 0; v < NC; v++) for (const s of [-1, 1]) for (let g = m; g <= t; g++) { const o = v * NG, i = o + Math.round(t + s * g); R[i] = Math.min(R[i], R[o + Math.round(t + s * m)] + .001); } }
  const lay = q => { const g = (Math.atan2(q.x, q.z - z0) / GOC + 1) / 2 * (NG - 1), v = (q.y - DAY) / (DINH - DAY) * (NC - 1); if (g < 0 || g > NG - 1 || v < 0 || v > NC - 1) return 0; const i = Math.min(NG - 2, Math.floor(g)), j = Math.min(NC - 2, Math.floor(v)), x = g - i, y = v - j, o = j * NG + i; return (R[o] * (1 - x) + R[o + 1] * x) * (1 - y) + (R[o + NG] * (1 - x) + R[o + NG + 1] * x) * y; };
  const n = new T.Vector3(), I = new T.Matrix4(), q = new T.Vector3();
  const cach = u => Math.hypot(u.x, u.z - z0) - lay(u);
  const huong = u => { const e = .003, d = cach(u); n.set(cach(q.set(u.x + e, u.y, u.z)) - d, 0, cach(q.set(u.x, u.y, u.z + e)) - d); return n.lengthSq() < 1e-10 ? n.set(u.x, 0, u.z - z0).normalize() : n.normalize(); };
  return { cach, hinh: { type: 'da', calculateCollision(mt, vt, r, ra) { const u = p.copy(vt).applyMatrix4(I.copy(mt).invert()); if (!lay(u)) return 1; const d = cach(u) - r; if (d < 0) ra.copy(huong(u)).transformDirection(mt); return d; } } };
}
export function taoToc(T, canh, { ti = 1, doi = [0, 0, 0], tam = null, gio = 1 } = {}) {
  const B = {}; canh.updateMatrixWorld(true); canh.traverse(o => { if (o.isBone) B[o.name] = o; }); const dau = B.head; if (!dau || !B.toc_0_0) return { chay() {}, dat() {}, xuong: 0 };
  const w = p => new T.Vector3(...p).multiplyScalar(ti).add(new T.Vector3(...doi));
  // vat can: be mat da that (ban kinh quanh truc dau theo goc va do cao), khong dung qua cau gan dung nen toc khong chui vao ma
  const da = truongDa(T, canh, dau), can = [new VRMSpringBoneCollider(da.hinh)]; dau.add(can[0]);
  // khung theo dau co tre: chay deu thi toc khong bi keo le, chi dua khi tang giam toc hoac quay dau
  const khung = new T.Object3D(), vd = new T.Vector3(), qd = new T.Quaternion(), qc = new T.Quaternion(); (tam || canh.parent || canh).add(khung); const theo = k => { dau.getWorldPosition(vd); khung.parent.worldToLocal(vd); dau.getWorldQuaternion(qd).premultiply(khung.parent.getWorldQuaternion(qc).invert()); khung.position.lerp(vd, k[0]); khung.quaternion.slerp(qd, k[1]); khung.updateMatrixWorld(true); }; theo([1, 1]);
  // khoang ho can giu cua tung dot = phan day cua lon toc ve phia da, do luc dung yen
  const HO = {}; canh.traverse(o => { if (!o.isSkinnedMesh || o.name !== 'soi') return; const S = o.skeleton, h = S.bones.indexOf(dau), M = new T.Matrix4().multiplyMatrices(S.boneInverses[h], o.bindMatrix), P = o.geometry.attributes.position, A = o.geometry.attributes.skinIndex, W = o.geometry.attributes.skinWeight, u = new T.Vector3(); for (let i = 0; i < P.count; i++) { const d = da.cach(u.fromBufferAttribute(P, i).applyMatrix4(M)); for (let k = 0; k < 2; k++) if (W.getComponent(i, k) > .25) { const n = S.bones[A.getComponent(i, k)].name; (HO[n] ??= []).push(d); } } });
  const ho = (c, j) => { const n = `toc_${c}_${j}`, x = da.cach(dau.worldToLocal(B[n].getWorldPosition(new T.Vector3()))), l = [...(HO[n] || []), ...(HO[`toc_${c}_${j - 1}`] || [])].sort((a, b) => a - b), t = l.length ? l[Math.floor(l.length * .04)] : x; return Math.max(-.004, Math.min(x - .0004, x - t + .0025, .009)); };
  const M = new VRMSpringBoneManager(), J = [], nhom = [{ colliders: can }];
  for (let c = 0; B[`toc_${c}_0`]; c++) for (let j = 0; j < 5; j++) { const a = B[`toc_${c}_${j}`], b = B[`toc_${c}_${j + 1}`], l = b.position.length() * ti, cung = l * [11, 6.5, 4.6, 3.6, 3][j] * (1 + .12 * Math.sin(c * 2.4)), s = new VRMSpringBoneJoint(a, b, { hitRadius: ho(c, j + 1), stiffness: cung, dragForce: .42, gravityPower: 1 }, nhom);
    s.center = khung; s.limit = new VRMSpringBoneLimitCone({ angle: [6, 13, 18, 20, 22][j] * Math.PI / 180 }); s._k = cung; s._c = c; s._j = j; M.addJoint(s); J.push(s); }
  canh.updateMatrixWorld(true); if (tam) tam.updateMatrixWorld(true); M.setInitState();
  const q0 = dau.getWorldQuaternion(new T.Quaternion()).invert(), q = new T.Quaternion(), g = new T.Vector3(), H = 1 / 60; let du = 0, t = 0;
  // trong luc: chi phan doi khac di khi dau nghieng, nen dung yen thi giu dung dang toc trong anh; them gio rat nhe
  const buoc = () => { t += H; theo([.85, .2]); dau.getWorldQuaternion(q).multiply(q0); g.set(0, 1, 0).applyQuaternion(q); g.y -= 1; const s = Math.sin(t * 1.3) * .6 + Math.sin(t * 2.17 + 1) * .4;
    for (const j of J) { const p = t * 1.7 + j._c * .9 - j._j * .35, a = gio * .05 * (.6 + .4 * s) * (j._j / 4); j.settings.gravityDir.set(g.x * .24 + Math.sin(p) * a, g.y * .24, g.z * .24 + Math.cos(p * .8) * a).multiplyScalar(j._k); } M.update(H); };
  // buoc cuoi: gioi han goc cua lo xo co luc giu lon toc lai trong ma, nen day han dau va giua tung dot ra ngoai da
  const A = new T.Vector3(), E = new T.Vector3(), F = new T.Vector3(), Z = new T.Vector3(), q1 = new T.Quaternion(), q2 = new T.Quaternion();
  const dayRa = () => { for (const j of J) { const a = j.bone, b = j.child, r = j.settings.hitRadius; a.updateWorldMatrix(false, false); for (let l = 0; l < 3; l++) { b.updateWorldMatrix(false, false); A.setFromMatrixPosition(a.matrixWorld); E.setFromMatrixPosition(b.matrixWorld); let sau = 0; Z.set(0, 0, 0); for (const f of [1, .5]) { F.lerpVectors(A, E, f); const d = da.hinh.calculateCollision(dau.matrixWorld, F, f === 1 ? r : Math.min(r, .8 * (j._r0 ?? r)), ra) / f; if (d < sau) { sau = d; Z.copy(ra); } }
      if (sau > -1e-5) break; const d0 = E.clone().sub(A).normalize(), d1 = E.addScaledVector(Z, -sau).sub(A).normalize(); a.parent.getWorldQuaternion(q2); q1.setFromUnitVectors(d0, d1); { const g = 2 * Math.acos(Math.min(1, Math.abs(q1.w))); if (g > .1) q1.slerp(q2.clone().identity(), 1 - .1 / g); } a.quaternion.premultiply(q2).premultiply(q1).premultiply(q2.invert()); a.updateMatrix(); a.updateWorldMatrix(false, false); } b.updateWorldMatrix(false, false); } }, ra = new T.Vector3();
  J.forEach((j, i) => { j._r0 = j._j ? J[i - 1].settings.hitRadius : -.004; });
  return { xuong: J.length, cach: da.cach, chay(dt) { du += Math.min(dt, .1); canh.updateMatrixWorld(true); if (tam) tam.updateMatrixWorld(true); while (du >= H) { buoc(); du -= H; } dayRa(); }, dat() { theo([1, 1]); M.reset(); du = 0; } };
}
