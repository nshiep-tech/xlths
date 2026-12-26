// Dong co chuyen dong: khong phu thuoc Three.js, chay duoc trong trinh duyet va Node.
// Vao: clip.json (dung, di) va dich den. Ra: goc xoay cuc bo tung xuong + vi tri goc, moi khung hinh.
const mul = (a, b) => [a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0], a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
const inv = q => [-q[0], -q[1], -q[2], q[3]], len = v => Math.hypot(...v), sub = (a, b) => [a[0]-b[0], a[1]-b[1], a[2]-b[2]], add = (a, b) => [a[0]+b[0], a[1]+b[1], a[2]+b[2]], sc = (a, k) => [a[0]*k, a[1]*k, a[2]*k], dot = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2], cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
const act = (q, v) => { const t = sc(cross(q, v), 2); return add(add(v, sc(t, q[3])), cross(q, t)); };
const nrm = q => { const l = Math.hypot(...q); return q.map(x => x/l); }, ry = a => [0, Math.sin(a/2), 0, Math.cos(a/2)], rx = a => [Math.sin(a/2), 0, 0, Math.cos(a/2)], rz = a => [0, 0, Math.sin(a/2), Math.cos(a/2)];
const slerp = (a, b, t) => { let d = a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3], s = 1; if (d < 0) { d = -d; s = -1; } if (d > .9995) return nrm(a.map((x, i) => x+(s*b[i]-x)*t)); const o = Math.acos(d), k = Math.sin(o), p = Math.sin((1-t)*o)/k, r = s*Math.sin(t*o)/k; return a.map((x, i) => x*p+b[i]*r); };
const arc = (a, b) => { const u = sc(a, 1/len(a)), v = sc(b, 1/len(b)), c = cross(u, v); return nrm([...c, 1+dot(u, v)]); };
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ss = x => { x = clamp(x, 0, 1); return x*x*(3-2*x); };
const yawOf = q => { const f = act(q, [0, 0, 1]); return Math.atan2(f[0], f[2]); };
const at = (L, f, loop = true) => { const n = L.length, i = Math.floor(f), k = f-i, a = L[((i%n)+n)%n], b = L[(((i+1)%n)+n)%n]; return Array.isArray(a) ? slerp(a, b, k) : a+(b-a)*k; };
export const Q = { mul, inv, act, slerp, arc, ry, rx, rz, nrm, wrap, clamp, ss, yawOf };

export class DongCo {
  constructor(clip, san = 0) {
    this.c = clip; this.san = san; this.ten = Object.keys(clip.di); const H = clip.H; this.H = H; this.cha = clip.cha;
    this.thuTu = Object.keys(clip.cha).filter(k => k !== 'Root' && !/_half|_twist|^eye/.test(k)).sort((a, b) => this.sau(a)-this.sau(b));
    this.off = {}; for (const k of this.thuTu) this.off[k] = sub(H[k], this.cha[k] ? H[this.cha[k]] : [0, 0, 0]);
    this.off.pelvis = H.pelvis; this.x = 0; this.z = 0; this.yaw = 0; this.v = 0; this.om = 0; this.ph = .2; this.w = 0; this.t = 0; this.tut = 0; this.nhin = 0; this.dich = null; this.vmax = clip.sai/clip.chu_ky; this.them = { upperarm_l: rz(.13), upperarm_r: rz(-.13) };      // dang tay nhe cho khoi cham hong
    this.ch = {}; for (const s of 'lr') this.ch[s] = { o: [0, 0], yo: 0, khoa: false, L: null, buoc: null, y: 0 };
    this.goi = [H['calf_l'], H['foot_l']]; this.l1 = len(sub(H.thigh_l, H.calf_l)); this.l2 = len(sub(H.calf_l, H.foot_l));
  }
  sau(k) { let n = 0; while (this.cha[k]) { k = this.cha[k]; n++; } return n; }
  denDiem(x, z, yaw = null) { this.dich = { x, z, yaw }; }
  quayVe(yaw) { this.dich = { x: this.x, z: this.z, yaw, taiCho: true }; }
  dung() { this.dich = null; }
  dieuHuong(dt) {
    let vT = 0, om = 0; const d = this.dich; this.lech = 0;
    if (d) {
      const dx = d.x-this.x, dz = d.z-this.z, r = Math.hypot(dx, dz);
      if (d.taiCho || r < .06 && this.v < .25) { const a = d.yaw === null ? 0 : wrap(d.yaw-this.yaw); this.lech = a; om = clamp(3*a, -1.9, 1.9); d.taiCho = true; if (Math.abs(a) < .02 && this.v < .02) this.dich = null; }
      else { const a = wrap(Math.atan2(dx, dz)-this.yaw); this.lech = a; om = clamp(3.2*a, -2, 2)*ss(r/.3+.1); const g = Math.abs(a); vT = Math.min(this.vmax, Math.sqrt(2*.75*r))*(g > 1.1 ? 0 : Math.cos(g)**1.5); if (this.v < .1 && g > .6) vT = 0; }
    }
    this.v += clamp(vT-this.v, -1.5*dt, 1.1*dt); this.om += clamp(om-this.om, -9*dt, 9*dt); this.yaw = wrap(this.yaw+this.om*dt); this.x += Math.sin(this.yaw)*this.v*dt; this.z += Math.cos(this.yaw)*this.v*dt;
  }
  update(dt) {
    dt = Math.min(dt, .05); this.t += dt; const c = this.c; const di0 = this.w > .22; this.dieuHuong(dt);
    const r = this.v/this.vmax, wT = ss(r/.75); this.w += (wT-this.w)*(1-Math.exp(-dt/.07)); const w = this.w, di = w > .22;
    if (!di0 && !di && this.v > 0 && this.w < .12) { const n = this.ch.r.buoc ? .2 : this.ch.l.buoc ? .66 : this.chanTruoc(); this.ph = n; } else this.ph = (this.ph+this.v*dt/(c.sai*Math.max(.5, w)))%1;
    const L = {}, fd = this.t*c.fps, fw = this.ph*c.di_y.length; for (const k of this.ten) L[k] = slerp(at(c.dung[k], fd), at(c.di[k], fw), w);
    this.nhin += (clamp(this.lech, -1.2, 1.2)-this.nhin)*(1-Math.exp(-dt/.18)); const h = this.nhin; for (const [k, a] of [['spine_02', .1], ['spine_03', .14], ['neck_01', .2], ['head', .3]]) L[k] = mul(ry(h*a), L[k]);
    L.neck_01 = mul(rx(-.1*w), L.neck_01); L.head = mul(rx(-.17*w), L.head);                 // nguoi mau goc nhin xuong san
    this.matYaw = clamp(h*.35, -.4, .4); for (const k in this.them) L[k] = L[k] ? mul(this.them[k], L[k]) : this.them[k];
    const by = at(c.dung_y, fd)*(1-w)+at(c.di_y, fw)*w, bx = at(c.di_x, fw)*w, base = ry(this.yaw), P = {}, W = {};
    const goc = add([this.x, 0, this.z], act(base, [this.off.pelvis[0]+bx, this.off.pelvis[1]+by, this.off.pelvis[2]]));
    const fk = y => { for (const k of this.thuTu) { const p = this.cha[k]; if (k === 'pelvis') { W[k] = mul(base, L[k]); P[k] = [goc[0], goc[1]-y, goc[2]]; } else { W[k] = L[k] ? mul(W[p], L[k]) : W[p]; P[k] = add(P[p], act(W[p], this.off[k])); } } };
    fk(0);
    // chan: khoa diem dat, buoc bu khi dung hoac quay tai cho
    const T = {}; for (const s of 'lr') {
      const f = this.ch[s], A = P['foot_'+s], q = W['foot_'+s], fy = yawOf(q), tho = c.cham[s], cham = di ? (tho[Math.floor(fw)%tho.length] && tho[Math.floor(fw+1.5)%tho.length] && !f.nha ? 1 : 0) : 1, o2 = this.ch[s === 'l' ? 'r' : 'l']; let up = 0; if (!di || !tho[Math.floor(fw)%tho.length]) f.nha = false;
      const bo = yo => { const v = act(mul(ry(yo), q), this.off['ball_'+s]); return [A[0]+v[0], A[2]+v[2]]; }, cur = () => { const g = bo(f.yo); return [g[0]+f.o[0], g[1]+f.o[1], fy+f.yo]; }, giu = () => { f.yo = wrap(f.L[2]-fy); const g = bo(f.yo); f.o = [f.L[0]-g[0], f.L[1]-g[1]]; };
      if (di) { f.buoc = null; if (cham) { if (!f.khoa) { f.khoa = true; f.L = cur(); } giu(); } else { f.khoa = false; const k = Math.exp(-dt/.13); f.o = sc([...f.o, 0], k).slice(0, 2); f.yo *= k; } f.nhac = f.nhac*Math.exp(-dt/.06) || 0; }
      else {
        if (!f.buoc && !f.khoa) f.buoc = { t: 0, a: cur(), y: f.y, T: .34 };                              // vua dung khi chan con tren khong
        if (!f.buoc) { giu(); const e = Math.hypot(...f.o), nhanh = Math.abs(this.om) > .3; if (!o2.buoc && (this.v < .3) && (e > (nhanh ? .06 : .035) || Math.abs(f.yo) > (nhanh ? .3 : .12)) && !(this.sauBuoc === s && (Math.hypot(...o2.o) > .035 || Math.abs(o2.yo) > .12))) { f.buoc = { t: 0, a: [...f.L], y: 0, T: clamp(.3+e*.5, .32, .46) }; f.khoa = false; this.sauBuoc = s; } }
        if (f.buoc) { const b = f.buoc; b.t += dt/b.T; const k = ss(b.t), con = Math.max(0, 1-b.t)*b.T, ly = this.om*con*.9, g0 = bo(0), dx = g0[0]-this.x, dz = g0[1]-this.z, e = [this.x+dx*Math.cos(ly)+dz*Math.sin(ly), this.z-dx*Math.sin(ly)+dz*Math.cos(ly)], n = [b.a[0]+(e[0]-b.a[0])*k, b.a[1]+(e[1]-b.a[1])*k, b.a[2]+wrap(fy+ly-b.a[2])*k]; f.yo = wrap(n[2]-fy); const g = bo(f.yo); f.o = [n[0]-g[0], n[1]-g[1]]; up = .045*Math.sin(Math.PI*clamp(b.t, 0, 1))+b.y*(1-k); if (b.t >= 1) { f.buoc = null; f.khoa = true; f.L = n; } }
      }
      const q2 = mul(ry(f.yo), q), H = this.H, go = act(q2, [0, -H['foot_'+s][1]+this.san, -.045]), mu = act(q2, [H['ball_'+s][0]-H['foot_'+s][0], -H['foot_'+s][1]+this.san, H['ball_'+s][2]-H['foot_'+s][2]]), thap = Math.min(go[1], mu[1]);
      const nen = this.san-thap, yf = A[1]; let y = (di && !cham || f.buoc) ? Math.max(di ? yf : nen+up, nen) : nen; if (f.yl === undefined) f.yl = y; const tay = di ? .06 : .03; f.yl = y+(f.yl-y)*Math.exp(-dt/tay); y = Math.max(f.yl, nen); f.y = y-nen; T[s] = { p: [A[0]+f.o[0], y, A[2]+f.o[1]], q: q2 };
    }
    // ha hong neu chan khong voi toi
    const Lm = (this.l1+this.l2)*.996; let can = 0; for (const s of 'lr') { const h = P['thigh_'+s], p = T[s].p, r2 = (h[0]-p[0])**2+(h[2]-p[2])**2; const e = h[1]-p[1]-Math.sqrt(Math.max(.01, Lm*Lm-r2)); if (di && e > .03 && this.ch[s].khoa) this.ch[s].nha = true; can = Math.max(can, e); } can = clamp(can, 0, .12); this.tut += (can-this.tut)*(1-Math.exp(-dt/(can > this.tut ? .03 : .12))); fk(this.tut);
    for (const s of 'lr') {
      const h = P['thigh_'+s], k = P['calf_'+s], a = P['foot_'+s], p = T[s].p, d0 = sub(p, h), D = clamp(len(d0), .2, (this.l1+this.l2)*.9995), u = sc(d0, 1/len(d0)), u0 = sub(a, h), un = sc(u0, 1/len(u0)), kh = sub(k, h); let po = sub(kh, sc(un, dot(kh, un))); const fw_ = act(W['pelvis'], [0, 0, 1]); po = add(po, sc(fw_, .02)); po = act(arc(un, u), po); po = sub(po, sc(u, dot(po, u))); po = sc(po, 1/len(po));
      const x = (D*D+this.l1**2-this.l2**2)/(2*D), y = Math.sqrt(Math.max(0, this.l1**2-x*x)), kn = add(h, add(sc(u, x), sc(po, y))), an = add(h, sc(u, D)); W['thigh_'+s] = mul(arc(kh, sub(kn, h)), W['thigh_'+s]); W['calf_'+s] = mul(arc(sub(a, k), sub(an, kn)), W['calf_'+s]); W['foot_'+s] = T[s].q; P['calf_'+s] = kn; P['foot_'+s] = an; W['ball_'+s] = mul(T[s].q, L['ball_'+s] || [0, 0, 0, 1]); P['ball_'+s] = add(an, act(T[s].q, this.off['ball_'+s]));
      for (const [k_, pa] of [['thigh_', 'pelvis'], ['calf_', 'thigh_'], ['foot_', 'calf_'], ['ball_', 'foot_']]) L[k_+s] = nrm(mul(inv(W[pa === 'pelvis' ? pa : pa+s]), W[k_+s]));
    }
    L.pelvis = W.pelvis; this.P = P; this.W = W; this.L = L; this.cham = { l: di ? !!this.ch.l.khoa : !this.ch.l.buoc, r: di ? !!this.ch.r.khoa : !this.ch.r.buoc }; return this;
  }
  chanTruoc() { return this.lech > 0 ? .2 : .66; }
}
// xuong phu: tinh tu goc cua khop con
export function xuongPhu(L) {
  const o = {}; for (const s of ['_l', '_r']) { for (const k of ['lowerarm', 'calf', 'thigh', 'upperarm']) { const q = L[k+s] || [0, 0, 0, 1], a = 2*Math.acos(clamp(Math.abs(q[3]), 0, 1)); o[k+'_half'+s] = { q: slerp([0, 0, 0, 1], q, .5), s: 1/Math.cos(a/4) }; } const q = L['hand'+s] || [0, 0, 0, 1]; o['lowerarm_twist'+s] = { q: slerp([0, 0, 0, 1], q, .5), s: 1 }; } return o;
}
