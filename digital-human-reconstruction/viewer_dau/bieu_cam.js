// He bieu cam khuon mat: FACS (hinh ICT-FaceKit, MIT) + mat + chop mat + khau hinh. Moi buoc tinh theo giay troi qua, khong theo so khung hinh.
// Dung: const mat = taoMat(T, canh, { cam }); moi khung hinh: mat.chay(dt); mat.camXuc.dat('vui', 1); mat.noi.doc('xin chao');
// Chi FacialRigController dung Three.js. Cac lop con lai tinh ra so, dung lai duoc cho trinh ve khac.
const kep = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), tron = x => { x = kep(x); return x * x * (3 - 2 * x); }, rnd = (a, b) => a + Math.random() * (b - a);
const HAI = ['browDown', 'browInnerUp', 'browOuterUp', 'cheekPuff', 'cheekSquint', 'eyeBlink', 'eyeLookDown', 'eyeLookUp', 'eyeSquint', 'eyeWide', 'mouthDimple', 'mouthFrown', 'mouthLowerDown', 'mouthPress', 'mouthSmile', 'mouthStretch', 'mouthUpperUp', 'noseSneer'];
// ten tat theo yeu cau -> hinh trong tep
const TEN = { cheekRaise: 'cheekSquint', lipPucker: 'mouthPucker', lipPress: 'mouthPress', mouthOpen: 'jawOpen' };
const tach = o => { const r = {}; for (let k in o) { const v = o[k]; k = TEN[k] || k; k = k.replace(/Left$/, '_L').replace(/Right$/, '_R'); if (k === 'mouth_L' || k === 'mouth_R') k = k === 'mouth_L' ? 'mouthLeft' : 'mouthRight'; if (HAI.includes(k)) { r[k + '_L'] = (r[k + '_L'] || 0) + v; r[k + '_R'] = (r[k + '_R'] || 0) + v; } else r[k] = (r[k] || 0) + v; } return r; };

// 16 trang thai theo bang mau. m: co mat, dau: [cui, quay, nghieng] do, nhin: [ngang, doc] do so voi huong mat, chop: nhip chop mat, h: mat co giu tiep xuc khong
export const CAM_XUC = {
  thuong: { ten: 'Bình thường', m: {} },
  vui: { ten: 'Vui vẻ', m: { mouthSmile: .68, cheekSquint: .6, eyeSquint: .4, eyeBlink: .10, mouthUpperUp: .3, mouthLowerDown: .16, jawOpen: .04 }, dau: [2, 0, 7] },
  cuoi: { ten: 'Cười lớn', m: { mouthSmile: .92, jawOpen: .36, mouthUpperUp: .38, mouthLowerDown: .15, cheekSquint: .9, eyeSquint: .3, eyeBlink: .93, browInnerUp: .12, noseSneer: .06 }, dau: [-7, 0, 4], rung: 1 },
  buon: { ten: 'Buồn', m: { browInnerUp: 1.15, browDown: .45, mouthFrown: .95, mouthShrugLower: .35, eyeBlink: .04, cheekSquint: .1 }, dau: [9, 0, -2], nhin: [3, -13], chop: .8 },
  gian: { ten: 'Tức giận', m: { browDown: 1.4, eyeSquint: .6, eyeBlink: .13, noseSneer: .22, mouthFrown: .85, mouthPress: .4, mouthShrugLower: .3 }, dau: [9, 0, 0], chop: .6 },
  ngacNhien: { ten: 'Ngạc nhiên', m: { browInnerUp: .8, browOuterUp: .75, eyeWide: .85, jawOpen: .34, mouthFunnel: .28 }, dau: [-2, 0, 0], chop: .4 },
  so: { ten: 'Sợ hãi', m: { browInnerUp: 1.4, browDown: .6, eyeWide: .3, mouthStretch: .42, mouthFrown: .3, mouthLowerDown: .24, jawOpen: .07 }, dau: [5, 0, 0], chop: 1.6, run: 1 },
  khoChiu: { ten: 'Khó chịu', m: { browDown: 1.25, noseSneer: .5, eyeSquint: .55, eyeBlink: .1, mouthFrown: .7, mouthShrugLower: .2, cheekSquint: .3 }, dau: [1, -4, 3], chop: .9 },
  ngoNgac: { ten: 'Ngơ ngác', m: { browInnerUp: .75, browOuterUp_L: .3, browDown_R: .45, browDown_L: .15, eyeWide: .1, jawOpen: .08, mouthUpperUp: .1, mouthRight: .1, mouthFrown: .2 }, dau: [0, -2, 11] },
  toMo: { ten: 'Tò mò', m: { browInnerUp: .3, browOuterUp: .32, eyeWide: .22, jawOpen: .04, mouthSmile: .1, mouthUpperUp: .06 }, dau: [3, -4, 9], chop: .8 },
  xauHo: { ten: 'Xấu hổ', m: { mouthSmile: .55, mouthPress: .15, mouthUpperUp: .12, cheekSquint: .55, eyeBlink: .62, browInnerUp: .4, cheekBlush: 1 }, dau: [13, -5, 7], nhin: [-8, -16] },
  suyTu: { ten: 'Suy tư', m: { browInnerUp: .22, browDown_L: .22, browOuterUp_R: .15, mouthPucker: .14, mouthPress: .15, eyeSquint: .1 }, dau: [-2, 5, 4], nhin: [15, 13], chop: .7 },
  met: { ten: 'Mệt mỏi', m: { eyeBlink: .42, browInnerUp: .42, mouthFrown: .16, jawOpen: .03 }, dau: [8, 0, 5], nhin: [0, -8], chop: 1.3, cham: 1, ngap: 1 },
  buc: { ten: 'Bực bội', m: { browDown: 1.3, eyeSquint: .5, eyeBlink: .1, mouthPucker: .22, cheekPuff: .34, mouthFrown: 1, mouthShrugLower: .55 }, dau: [5, 0, 0], chop: .8 },
  hanhPhuc: { ten: 'Hạnh phúc', m: { mouthSmile: .68, mouthPress: .12, cheekSquint: .62, eyeBlink: .9, browInnerUp: .22, cheekBlush: .45 }, dau: [-8, 0, 5] },
  loLang: { ten: 'Lo lắng', m: { browInnerUp: 1.25, browDown: .5, mouthFrown: .5, mouthPress: .3, eyeWide: .06 }, dau: [6, 0, 0], chop: 1.4 }
};

/** Noi so voi mo hinh: hinh bieu cam, xuong mat, xuong dau, bong da khi co mat di chuyen. */
export class FacialRigController {
  constructor(T, canh, chong = false) { this.chong = chong;
    this.luoi = []; this.xuong = {}; canh.traverse(o => { if (o.morphTargetDictionary && 'jawOpen' in o.morphTargetDictionary) this.luoi.push(o); if (o.isBone) this.xuong[o.name] = o; });
    this.nghi = {}; for (const k of ['eye_l', 'eye_r', 'head', 'neck_01']) if (this.xuong[k]) this.nghi[k] = this.xuong[k].quaternion.clone();
    // vi tri mat luc nghi cho biet ti le va cho dat dau (tep rieng phan dau: ti = 1, doi = 0)
    { const o = this.luoi.find(o => o.skeleton), p = k => { const i = o ? o.skeleton.bones.findIndex(b => b.name === k) : -1; return i < 0 ? null : new T.Vector3().setFromMatrixPosition(o.skeleton.boneInverses[i].clone().invert()); }, a = p('eye_l'), b = p('eye_r'); this.ti = a && b ? (a.x - b.x) / .06068 : 1; this.doi = a && b ? new T.Vector3((a.x + b.x) / 2, (a.y + b.y) / 2 - .03749 * this.ti, (a.z + b.z) / 2 - .07977 * this.ti) : new T.Vector3(); }
    this.T = T; this.e = new T.Euler(0, 0, 0, 'YXZ'); this.q = new T.Quaternion(); this.luoi.forEach(o => this.bong(o)); this.gia = {}; this.nep = { value: new T.Vector4() }; this.luoi.forEach(o => this.nhan(o));
  }
  /** Da khong nhan den (mau in san), nen nep nhan phai tinh thanh do toi theo tung hinh: be mat lom vao hoac quay xuong thi toi. */
  bong(o) {
    if (!/^(mat|gay)$/.test(o.name) || o.geometry.morphAttributes.color) return; const T = this.T, g = o.geometry, P = g.attributes.position, n = P.count, I = g.index.array, id = new Int32Array(n), M = new Map(); let m = 0;
    for (let i = 0; i < n; i++) { const k = Math.round(P.getX(i) * 1e5) + ',' + Math.round(P.getY(i) * 1e5) + ',' + Math.round(P.getZ(i) * 1e5); let v = M.get(k); if (v === undefined) M.set(k, v = m++); id[i] = v; }
    const ti = this.ti, doi = this.doi;
    const p0 = new Float32Array(m * 3), dem = new Float32Array(m), p = new Float32Array(m * 3), N = new Float32Array(m * 3), tb = new Float32Array(m * 3), out = [];
    for (let i = 0; i < n; i++) { const v = id[i] * 3; p0[v] = P.getX(i); p0[v + 1] = P.getY(i); p0[v + 2] = P.getZ(i); } for (const i of I) dem[id[i]] += 2;
    const tinh = () => { N.fill(0); tb.fill(0); for (let t = 0; t < I.length; t += 3) { const a = id[I[t]] * 3, b = id[I[t + 1]] * 3, c = id[I[t + 2]] * 3, x1 = p[b] - p[a], y1 = p[b + 1] - p[a + 1], z1 = p[b + 2] - p[a + 2], x2 = p[c] - p[a], y2 = p[c + 1] - p[a + 1], z2 = p[c + 2] - p[a + 2], nx = y1 * z2 - z1 * y2, ny = z1 * x2 - x1 * z2, nz = x1 * y2 - y1 * x2;
        for (const v of [a, b, c]) { N[v] += nx; N[v + 1] += ny; N[v + 2] += nz; for (let j = 0; j < 3; j++) tb[v + j] += p[a + j] + p[b + j] + p[c + j] - p[v + j]; } }
      const s = new Float32Array(m * 2); for (let v = 0; v < m; v++) { const a = v * 3, l = Math.hypot(N[a], N[a + 1], N[a + 2]) || 1, d = dem[v] || 1; let h = 0; for (let j = 0; j < 3; j++) h += (tb[a + j] / d - p[a + j]) * N[a + j] / l; s[v * 2] = h / ti; s[v * 2 + 1] = (N[a + 1] * .55 + N[a + 2] * .83) / l; } return s; };
    p.set(p0); const s0 = tinh(), ten = Object.keys(o.morphTargetDictionary), mau = g.morphAttributes.position, tam = new Float32Array(m), sum = new Float32Array(m);
    for (const k of ten) { const D = mau[o.morphTargetDictionary[k]].array, C = new Float32Array(n * 3); if (!/^(eyeBlink|eyeLook|eyeWide)/.test(k)) { p.set(p0); for (let i = 0; i < n; i++) { const v = id[i] * 3; p[v] = p0[v] + D[i * 3]; p[v + 1] = p0[v + 1] + D[i * 3 + 1]; p[v + 2] = p0[v + 2] + D[i * 3 + 2]; } const s = tinh();
        for (let v = 0; v < m; v++) tam[v] = kep(-(s[v * 2] - s0[v * 2]) * 1500, -.55, .06) + kep((s[v * 2 + 1] - s0[v * 2 + 1]) * .5, -.28, .10);
        for (let l = 0; l < 2; l++) { sum.fill(0); for (let t = 0; t < I.length; t += 3) { const a = id[I[t]], b = id[I[t + 1]], c = id[I[t + 2]]; sum[a] += tam[b] + tam[c]; sum[b] += tam[a] + tam[c]; sum[c] += tam[a] + tam[b]; } for (let v = 0; v < m; v++) tam[v] = tam[v] * .5 + .5 * sum[v] / (dem[v] || 1); }
        for (let i = 0; i < n; i++) { const v = tam[id[i]] * (k.startsWith('mouthSmile') ? .6 : 1); C[i * 3] = v * .5; C[i * 3 + 1] = v * .85; C[i * 3 + 2] = v * .78; } }
      out[o.morphTargetDictionary[k]] = new T.BufferAttribute(C, 3); }
    // do ma: hinh khong dich dinh, chi doi mau
    const R = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const x = Math.abs(P.getX(i) - doi.x) / ti, y = (P.getY(i) - doi.y) / ti, z = (P.getZ(i) - doi.z) / ti; const w = o.name === 'mat' ? Math.exp(-(((x - .043) / .017) ** 2) - ((y - .004) / .015) ** 2) * (z > .02 ? 1 : 0) : 0; R[i * 3] = w * .03; R[i * 3 + 1] = -w * .20; R[i * 3 + 2] = -w * .13; }
    const k = mau.length; mau.push(new T.BufferAttribute(new Float32Array(n * 3), 3)); out.push(new T.BufferAttribute(R, 3)); o.morphTargetDictionary.cheekBlush = k; o.morphTargetInfluences.push(0);
    g.setAttribute('color', new T.BufferAttribute(new Float32Array(n * 3).fill(1), 3)); g.morphAttributes.color = out; o.material.vertexColors = true; o.material.needsUpdate = true;
  }
  /** Nep nhan manh hon luoi: ve thang trong bong do theo vi tri nghi cua da. x: giua hai may, y: tran, z: khoe mui, w: khoe mat */
  nhan(o) {
    if (o.name !== 'mat') return; o.material.onBeforeCompile = h => { h.uniforms.nep = this.nep; h.uniforms.cho = { value: new this.T.Vector4(this.doi.x, this.doi.y, this.doi.z, this.ti) }; h.vertexShader = 'varying vec3 vNghi; uniform vec4 cho;\n' + h.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvNghi = (position - cho.xyz) / cho.w;'); h.fragmentShader = 'varying vec3 vNghi; uniform vec4 nep;\nfloat vach(float d, float r) { return exp(-d * d / (r * r)); } float doan(float a, float b, float m, float x) { return smoothstep(a - m, a + m, x) * (1. - smoothstep(b - m, b + m, x)); }\n' + h.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      { vec3 q = vNghi * 1000.; float ax = abs(q.x), t = 0., g = 0.;
        if (q.z > 40.) { float lech = q.x > 0. ? .6 : 0.; g = nep.x * (.17 * vach(ax - 5.4 - lech - .012 * (q.y - 54.) * (q.y - 54.) * .4, 1.5) * doan(50., 57. - lech * 3., 5., q.y) + .15 * vach(ax - 5.6, 3.6) * doan(48., 61., 4., q.y));
        t += nep.y * .075 * (vach(q.y - 72. - 2. * cos(q.x * .09), 1.3) * (1. - smoothstep(2., 30., ax)) + .7 * vach(q.y - 80. - 1.6 * cos(q.x * .11 + .4), 1.3) * (1. - smoothstep(2., 26., ax)));
        float u = clamp((-10. - q.y) / 30., 0., 1.), x0 = 20.5 + 12.5 * u * (1.25 - .25 * u); t += nep.z * (.12 * vach(ax - x0, 1.5) + .06 * vach(ax - x0 + 1.6, 3.5)) * doan(-36., -12., 6., q.y); }
        diffuseColor.rgb *= 1. - clamp(t, 0., .6) * vec3(.6, 1., .95) - clamp(g, 0., .6) * vec3(.8, 1., .95); }`); }; o.material.customProgramCacheKey = () => 'nepnhan'; o.material.needsUpdate = true;
  }
  ghi(w) { const c = k => ((w[k + '_L'] || 0) + (w[k + '_R'] || 0)) / 2; this.nep.value.set(kep(c('browDown') * .85 + c('noseSneer') * .3, 0, 1.2), kep(c('browInnerUp') * .5 + c('browOuterUp') * .5 - .15), kep(c('mouthSmile') * .8 + c('noseSneer') * .5 + c('cheekSquint') * .15), 0); for (const o of this.luoi) for (const k in o.morphTargetDictionary) o.morphTargetInfluences[o.morphTargetDictionary[k]] = w[k] || 0; this.gia = w; }
  /** goc tinh bang do: x cui xuong, y quay sang trai nhan vat, z nghieng */
  quay(ten, x, y, z = 0) { const b = this.xuong[ten]; if (!b) return; const r = Math.PI / 180; (this.chong && ten === 'head' ? b.quaternion : b.quaternion.copy(this.nghi[ten])).multiply(this.q.setFromEuler(this.e.set(x * r, y * r, z * r))); }
}

/** Trang thai cam xuc doc lap voi trinh ve: cuong do, thoi gian, toc do chuyen, tat dan, tinh cach, du am vua trai qua. */
export class EmotionController {
  constructor() { this.nen = 'thuong'; this.nay = 'thuong'; this.cuong = 1; this.con = Infinity; this.toc = 1; this.tinh = { bieuLo: 1, coiMo: .5 }; this.duAm = {}; this.w = { thuong: 1 }; this.t = 0; }
  /** giay: giu bao lau roi tu diu ve nen; toc: 1 = binh thuong, 2 = nhanh gap doi */
  dat(ten, cuong = 1, { giay = Infinity, toc = 1 } = {}) { if (!CAM_XUC[ten]) return; if (ten !== this.nay) { this.duAm[this.nay] = kep((this.duAm[this.nay] || 0) + .12 * this.cuong, 0, .2); this.t = 0; } this.nay = ten; this.cuong = kep(cuong); this.con = giay; this.toc = toc; }
  chay(dt) {
    this.t += dt; if ((this.con -= dt) <= 0) { const n = this.nen; this.con = Infinity; this.dat(n, 1, { toc: .5 }); }
    for (const k in this.duAm) if ((this.duAm[k] *= Math.exp(-dt / 6)) < .01) delete this.duAm[k];
    const m = {}, dau = [0, 0, 0], nhin = [0, 0]; let chop = 1, dong = {}; const cong = (ten, c) => { const e = CAM_XUC[ten], x = tach(e.m); for (const k in x) m[k] = (m[k] || 0) + x[k] * c; (e.dau || []).forEach((v, i) => dau[i] += v * c); (e.nhin || []).forEach((v, i) => nhin[i] += v * c); chop += ((e.chop || 1) - 1) * c; for (const k of ['rung', 'run', 'cham', 'ngap']) if (e[k]) dong[k] = (dong[k] || 0) + c; };
    cong(this.nay, this.cuong * this.tinh.bieuLo); for (const k in this.duAm) if (k !== this.nay && k !== 'thuong') cong(k, this.duAm[k]); if (this.nay === 'thuong') m.mouthSmile_L = m.mouthSmile_R = (m.mouthSmile_L || 0) + .06 * this.tinh.coiMo;
    return { m, dau, nhin, chop, dong, t: this.t, laNhin: !!CAM_XUC[this.nay].nhin };
  }
}

/** Chop mat: khoang cach thay doi, hai mi lech nhau vai mili giay, thinh thoang chop doi, luc met thi chop cham. */
export class BlinkController {
  constructor() { this.cho = rnd(1, 3); this.t = -1; this.nhip = 1; this.lech = 0; }
  nhay(cham = 0) { if (this.t < 0) { this.t = 0; this.cham = cham; this.lech = rnd(-.005, .005); this.sau = rnd(.9, 1); this.doi = Math.random() < .12; } }
  chay(dt, { nhip = 1, cham = 0 } = {}) {
    const f = t => { const k = 1 + this.cham * 1.6, a = .075 * k, b = .035 * k, c = .17 * k; return t < 0 ? 0 : t < a ? tron(t / a) : t < a + b ? 1 : 1 - tron((t - a - b) / c); };
    if (this.t >= 0) { this.t += dt; const d = .28 * (1 + this.cham * 1.6) + .02; if (this.t > d) { this.t = -1; this.cho = this.doi ? .09 : kep(-Math.log(1 - Math.random() * .95) * 2.3 + 1.6, 1.6, 7) / Math.max(.1, nhip * this.nhip); return [0, 0]; } return [f(this.t) * this.sau, f(this.t - this.lech) * this.sau]; }
    if (this.nhip > 0 && (this.cho -= dt) <= 0) this.nhay(cham); return [0, 0];
  }
}

/** Mat nhin: diem dich, dao mat nhanh roi dung, rung rat nho khi dung, mat di truoc dau di sau, co luc roi mat di cho khac. */
export class EyeGazeController {
  constructor() { this.goc = [0, 0]; this.tu = [0, 0]; this.den = [0, 0]; this.t = 1; this.dai = .05; this.cho = .6; this.lech = [0, 0]; this.dau = [0, 0]; this.khoa = null; this.roi = false; }
  /** dich: [ngang, doc] do trong he cua dau luc nghi (thuong la huong toi nguoi xem) */
  chay(dt, dich, { emo = [0, 0], tranh = false, tinh = false, nghe = 0 } = {}) {
    if (!tinh && !this.khoa && (this.cho -= dt) <= 0) { const xa = !this.roi && Math.random() < (tranh ? .1 : nghe ? .1 : .24); this.roi = xa; this.lech = xa ? [rnd(8, 17) * (Math.random() < .5 ? -1 : 1), rnd(-9, 6)] : [rnd(-1.6, 1.6), rnd(-2.2, 1)]; this.cho = xa ? rnd(.5, 1.3) : rnd(.7, 2.6) * (nghe ? 1.5 : 1); }
    const k = this.khoa, q = k ? [k[0], k[1]] : tranh ? [emo[0] + this.lech[0] * .4, emo[1] + this.lech[1] * .4] : [dich[0] + this.lech[0], dich[1] + this.lech[1]]; const xa = Math.hypot(q[0] - this.den[0], q[1] - this.den[1]);
    if (xa > .5 && this.t >= 1) { this.tu = [...this.goc]; this.den = q; this.dai = .024 + .0024 * xa; this.t = 0; }                 // dao mat: thoi gian tang theo goc
    if (this.t < 1) { this.t = Math.min(1, this.t + dt / this.dai); const s = tron(this.t); this.goc = [0, 1].map(i => this.tu[i] + (this.den[i] - this.tu[i]) * s); } else this.goc = [0, 1].map(i => this.goc[i] + (q[i] - this.goc[i]) * (1 - Math.exp(-dt / .06)));
    const e = 1 - Math.exp(-dt / .32), phan = k ? .15 : .42; this.dau = [0, 1].map(i => this.dau[i] + (kep(this.goc[i], -40, 40) * phan - this.dau[i]) * e);                          // dau theo sau, chi nhan mot phan
    return { mat: [kep(this.goc[0] - this.dau[0], -30, 30), kep(this.goc[1] - this.dau[1], -24, 20)], dau: this.dau, nhay: xa > 14 && this.t < .3 };
  }
}

// khau hinh: AA E I O U moi khep, moi rang, luoi...
const KH = { sil: {}, AA: { jawOpen: .34, mouthLowerDown: .16, mouthUpperUp: .08 }, E: { jawOpen: .17, mouthStretch: .22, mouthUpperUp: .1, mouthLowerDown: .16 }, I: { jawOpen: .08, mouthStretch: .32, mouthSmile: .12, mouthUpperUp: .1, mouthLowerDown: .12 }, O: { jawOpen: .22, mouthFunnel: .5, mouthPucker: .12 }, U: { jawOpen: .09, mouthPucker: .55, mouthFunnel: .2 }, MBP: { mouthPress: .35, mouthRollLower: .16, mouthRollUpper: .12 }, FV: { mouthRollLower: .42, mouthUpperUp: .16, jawOpen: .04 }, TH: { jawOpen: .13, mouthLowerDown: .12, mouthUpperUp: .06 }, L: { jawOpen: .15, mouthLowerDown: .12 }, S: { jawOpen: .04, mouthStretch: .2, mouthLowerDown: .16, mouthUpperUp: .1 }, TD: { jawOpen: .09, mouthLowerDown: .1, mouthStretch: .08 }, KG: { jawOpen: .15, mouthStretch: .06 } };
/** Khop mieng theo day khau hinh co moc thoi gian: [{ v: 'AA', t: giay, d: giay }]. Chua co tieng thi doc() doan tu chu viet. */
export class LipSyncController {
  constructor() { this.day = []; this.t = 0; this.dang = false; }
  phat(day) { this.day = day; this.t = 0; this.dang = day.length > 0; }
  doc(chu) {
    const boDau = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd'), day = []; let t = .08; const them = (v, d) => { day.push({ v, t, d }); t += d; };
    for (const tu of chu.toLowerCase().split(/\s+/)) { const x = boDau(tu.replace(/[ơ]/g, 'e').replace(/[ư]/g, 'i')); const m = x.match(/^(ngh|ng|gh|gi|kh|nh|ph|th|tr|ch|qu|[bcdghklmnprstvx])?([aeiouy]*)(ng|nh|ch|[cmnpt])?/) || []; const dai = rnd(.16, .22);
      const P = { b: 'MBP', m: 'MBP', p: 'MBP', ph: 'FV', v: 'FV', th: 'TD', t: 'TD', d: 'TD', n: 'TD', nh: 'TD', l: 'L', s: 'S', x: 'S', ch: 'S', tr: 'S', gi: 'S', r: 'S', qu: 'U' }; if (m[1]) them(P[m[1]] || 'KG', .06);
      const N = { a: 'AA', e: 'E', i: 'I', y: 'I', o: 'O', u: 'U' }, ng = [...(m[2] || 'a')].slice(0, 3); ng.forEach(c => them(N[c], dai / ng.length)); if (m[3]) them(/[mp]/.test(m[3]) ? 'MBP' : /[nt]/.test(m[3]) ? 'TD' : 'KG', .06); if (/[,.!?]$/.test(tu)) them('sil', /,$/.test(tu) ? .22 : .42); }
    them('sil', .1); this.phat(day); return t;
  }
  chay(dt) { const o = {}; if (!this.dang) return { m: o, nhan: 0 }; this.t += dt; const cuoi = this.day.at(-1); if (this.t > cuoi.t + cuoi.d + .15) { this.dang = false; return { m: o, nhan: 0 }; }
    let tong = 0; const w = this.day.map(k => { const c = k.t + k.d / 2, r = k.d / 2 + .055, a = kep(1 - Math.abs(this.t - c) / r); return a * a * (3 - 2 * a); }); w.forEach(a => tong += a); w.forEach((a, i) => { if (a) { const x = tach(KH[this.day[i].v]); for (const k in x) o[k] = (o[k] || 0) + x[k] * a / Math.max(1, tong); } }); return { m: o, nhan: kep(o.jawOpen * 3 || 0) }; }
}

/** Tron cac lop va tranh xung dot: noi khong xoa cam xuc, mat dang nham thi khong mo to, moi mim thi ham khep. */
export class FacialAnimationBlender {
  constructor() { this.x = {}; this.v = {}; }
  // lo xo tat dan toi han: chuyen muot, khong giat; long may, mi nhanh hon mieng, dau cham nhat
  em(k, dich, dt, giay) { const w = 4.2 / giay, x = this.x[k] || 0, v = this.v[k] || 0, d = x - dich, e = Math.exp(-w * dt), c = (v + w * d) * dt; this.x[k] = dich + (d + c) * e; this.v[k] = (v - w * c) * e; return this.x[k]; }
  tron({ emo, noi, vi, tay, chop, mat, dt, toc }) {
    const w = {}, ten = new Set([...Object.keys(this.x).filter(k => k[0] !== '.'), ...Object.keys(emo), ...Object.keys(vi)]), dangNoi = this.em('.noi', Object.keys(noi).length ? 1 : 0, dt, .25);
    for (const k of ten) { let d = emo[k] || 0; if (/^(jawOpen|mouth(Press|Pucker|Funnel|Shrug|Roll|UpperUp|LowerDown))/.test(k)) d *= 1 - .8 * dangNoi; else if (/^mouth/.test(k)) d *= 1 - .3 * dangNoi; w[k] = this.em(k, d, dt, (/^brow|^eye/.test(k) ? .34 : /Blush/.test(k) ? 1.6 : .46) / toc) + (vi[k] || 0) * 1; }
    for (const k in noi) w[k] = (w[k] || 0) + noi[k]; for (const k in tay) w[k] = tay[k];
    [['_L', chop[0]], ['_R', chop[1]]].forEach(([s, b]) => { const doc = mat[1]; w['eyeLookUp' + s] = kep(doc / 20); w['eyeLookDown' + s] = kep(-doc / 24); let n = kep(w['eyeBlink' + s] || 0); n = n + (1 - n) * b; const con = 1 - n; w['eyeWide' + s] = (w['eyeWide' + s] || 0) * con; w['eyeSquint' + s] = (w['eyeSquint' + s] || 0) * con; w['cheekSquint' + s] = (w['cheekSquint' + s] || 0) * (1 - .55 * n); w['eyeLookDown' + s] *= con; w['eyeLookUp' + s] *= con; w['eyeBlink' + s] = n; w['eyeBlinkHalf' + s] = 4 * n * (1 - n);
      const c = kep(w['mouthSmile' + s] || 0); w['mouthFrown' + s] = (w['mouthFrown' + s] || 0) * (1 - c); w['browDown' + s] = kep((w['browDown' + s] || 0) - .5 * (w['browOuterUp' + s] || 0), 0, 1.4); const h = kep(w.jawOpen || 0); w['mouthPress' + s] = (w['mouthPress' + s] || 0) * (1 - kep(h * 4)); const su = kep(w['noseSneer' + s] || 0); w['mouthUpperUp' + s] = (w['mouthUpperUp' + s] || 0) - su * .0; });
    for (const k in w) w[k] = k === 'jawOpen' ? kep(w[k], 0, .75) : kep(w[k], 0, /^brow|Frown/.test(k) ? 1.4 : 1); return w;
  }
}

export function taoMat(T, canh, { cam = null, tinh = false, chong = false } = {}) {
  const rig = new FacialRigController(T, canh, chong), camXuc = new EmotionController(), chop = new BlinkController(), nhin = new EyeGazeController(), noi = new LipSyncController(), tr = new FacialAnimationBlender(); let s = rnd(0, 50); const v = new T.Vector3(), qd = new T.Quaternion(), qn = new T.Quaternion();
  const o = { rig, camXuc, chop, nhin, noi, tron: tr, tay: {}, nghe: 0, lac: 0, tinh, nghieng: 0, nham: null, muc: 0, cu: null,
    /** cu chi dau: 'gat' hoac 'lac', so lan */
    cuChi(loai, n = 1) { o.cu = { loai, n, t: 0 }; },
    /** goc (do) tu dau luc nghi toi diem nhin */
    huong() { const h = rig.xuong.head; if (!cam || !h) return [0, 0]; cam.getWorldPosition(v); const a = h.getWorldPosition(new T.Vector3()); a.y += .1; v.sub(a); h.parent.getWorldQuaternion(qd); qn.copy(chong ? h.quaternion : rig.nghi.head); v.applyQuaternion(qd.multiply(qn).invert()); const y = Math.atan2(v.x, v.z) * 180 / Math.PI, x = Math.atan2(v.y, Math.hypot(v.x, v.z)) * 180 / Math.PI; return Math.abs(y) > 75 ? [0, 0] : [kep(y, -38, 38), kep(x, -18, 18)]; },
    chay(dt) {
      dt = Math.min(dt, .1);
      // nhan vat o xa thi tinh thua hon (canh dong nguoi): giu nguyen net mat lan truoc, chi dat lai xuong
      if (o.muc && o.w) { o.du = (o.du || 0) + dt; o.dem = (o.dem || 0) + 1; if (o.dem % (o.muc > 1 ? 6 : 3)) { rig.quay('head', ...o.dau); rig.quay('eye_l', -o.mat[1], o.mat[0]); rig.quay('eye_r', -o.mat[1], o.mat[0]); return o; } dt = Math.min(o.du, .2); o.du = 0; }
      s += dt; const e = camXuc.chay(dt), n = noi.chay(dt), song = o.tinh ? 0 : 1, vi = {}, d = e.dong;
      // vi dong: rat nho, cham, hai ben khong deu
      const a = (f, p) => (Math.sin(s * f + p) * .6 + Math.sin(s * f * 1.73 + p * 2.1) * .4) * song; vi.browInnerUp_L = Math.max(0, a(.5, 0)) * .05; vi.browInnerUp_R = Math.max(0, a(.5, .5)) * .05; vi.mouthPress_L = Math.max(0, a(.37, 2) - .5) * .25; vi.mouthPress_R = Math.max(0, a(.37, 2.2) - .5) * .25; vi.mouthSmile_L = Math.max(0, a(.29, 4)) * .035; vi.mouthSmile_R = Math.max(0, a(.29, 4.4)) * .025; if (n.nhan) { vi.browOuterUp_L = vi.browOuterUp_R = Math.max(0, a(1.7, 1)) * .22; vi.browInnerUp_L += .06 * n.nhan; vi.browInnerUp_R += .06 * n.nhan; }
      if (d.rung) { const r = Math.max(0, Math.sin(s * 23)) * d.rung * song * tron(1.6 - (e.t % 4) * .7); vi.jawOpen = r * .06; e.dau[0] += r * 1.2; } if (d.run) { vi.mouthLowerDown_L = vi.mouthLowerDown_R = Math.abs(a(31, 0)) * .05 * d.run; e.dau[1] += a(27, 1) * .25 * d.run; }
      if (d.ngap && song) { const t = e.t % 9 - .6, y = tron(t / 1.1) * (1 - tron((t - 2.1) / .9)) * d.ngap; vi.jawOpen = y * .52; vi.mouthFunnel = y * .22; vi.eyeBlink_L = vi.eyeBlink_R = y * .6; vi.browDown_L = vi.browDown_R = y * .35; e.dau[0] -= y * 11; }
      if (o.nghe) { const t = s % 5.2; e.dau[0] += (t < .9 ? Math.sin(t / .9 * Math.PI * 2) * 3.2 * (t < .45 ? 1 : .6) : 0) * song; e.dau[2] += 4; }
      if (o.cu) { const c = o.cu, d = c.loai === 'gat' ? .55 : .62; c.t += dt; const u = c.t / d; if (u > c.n) o.cu = null; else { const b = Math.min(1, u * 4, (c.n - u) * 4); if (c.loai === 'gat') o.gatDau = (1 - Math.cos(u * 2 * Math.PI)) * 5.5 * b; else o.lacNhanh = Math.sin(u * 2 * Math.PI) * 10 * b; } } if (!o.cu) o.lacNhanh = o.gatDau = 0; e.dau[2] += o.nghieng;
      const D = (k, x, g) => tr.em(k, x, dt, g), h = o.huong(), nh = nhin.chay(dt, h, { emo: e.nhin, tranh: e.laNhin, tinh: o.tinh, nghe: o.nghe }); if (nh.nhay && Math.random() < .25) chop.nhay();
      const b = chop.chay(dt, { nhip: e.chop, cham: d.cham || 0 }), tho = Math.sin(s * 1.5) * song, L = D('.lac', o.lac, .5);
      const dau = [(o.gatDau || 0) + D('.dx', e.dau[0] + n.nhan * 1.6 * song, .7) - nh.dau[1] + tho * .35 + a(.9, 0) * .5 + L * 5 * Math.sin(s * 2.1 + 1), D('.dy', e.dau[1], .8) + nh.dau[0] + a(.55, 1) * 1.1 + L * 24 * Math.sin(s * 3.6) + (o.lacNhanh || 0), D('.dz', e.dau[2], .8) + a(.7, 2) * .7 + L * 3.4 * Math.sin(s * 1.8)];
      // mat giu diem nhin khi dau cui, nghieng theo cam xuc
      const mx = e.laNhin && !nhin.khoa ? nh.mat[0] : kep(nh.mat[0] - (nhin.khoa ? 0 : tr.x['.dy'] || 0), -30, 30), my = e.laNhin && !nhin.khoa ? nh.mat[1] : kep(nh.mat[1] + (nhin.khoa ? 0 : tr.x['.dx'] || 0), -24, 20);
      if (o.nham) { b[0] = Math.max(b[0], D('.nl', o.nham[0], .12)); b[1] = Math.max(b[1], D('.nr', o.nham[1], .12)); } else { const l = D('.nl', 0, .2), r = D('.nr', 0, .2); if (l > .01) b[0] = Math.max(b[0], l); if (r > .01) b[1] = Math.max(b[1], r); }
      const w = tr.tron({ emo: e.m, noi: n.m, vi, tay: o.tay, chop: b, mat: [mx, my], dt, toc: camXuc.toc }); rig.ghi(w); rig.quay('head', ...dau); const hoi = 1.6; rig.quay('eye_l', -my, kep(mx - hoi, -32, 32)); rig.quay('eye_r', -my, kep(mx + hoi, -32, 32)); o.w = w; o.mat = [mx, my]; o.dau = dau; return o;
    } };
  return o;
}
