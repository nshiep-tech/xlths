// Phan ung cua nhan vat: cham vao mat, su kien, cau go vao -> chuoi cam xuc + loi noi + cu chi dau. Dung chung cho ba trang xem.
// Day la luat viet tay, chua phai mo hinh ngon ngu. Muon gan bo nao that: thay ham hieu(), tra ve ten su kien trong SU_KIEN.
const bo = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd');
const chon = a => a[Math.floor(Math.random() * a.length)];

// moi buoc: cx cam xuc, m cuong do, s giu bao nhieu giay, noi cau noi, gat / lac: so lan. Nhieu mang = chon ngau nhien
export const SU_KIEN = {
  chao: [{ cx: 'ngacNhien', m: .35, s: .5 }, { cx: 'vui', m: .9, s: 4, noi: ['Chào anh, em là Hân.', 'Em chào anh, hôm nay mình tập gì nhỉ?'], gat: 1 }],
  tamBiet: [{ cx: 'vui', m: .8, s: 4, noi: ['Chào anh, hẹn gặp anh buổi sau nhé!'], gat: 1 }],
  camOn: [{ cx: 'hanhPhuc', m: .75, s: 3.5, noi: ['Dạ, không có gì đâu ạ.'], gat: 1 }],
  khen: [{ cx: 'ngacNhien', m: .4, s: .6 }, { cx: 'xauHo', m: .9, s: 4.5, noi: ['Anh khen làm em ngại quá.', 'Dạ, em cảm ơn anh.'] }],
  che: [{ cx: 'ngacNhien', m: .4, s: .6 }, { cx: 'buon', m: .8, s: 4.5, noi: ['Em sẽ cố gắng hơn ạ.'] }],
  chui: [{ cx: 'khoChiu', m: .8, s: 1.6 }, { cx: 'buc', m: .8, s: 4, noi: ['Anh nói vậy em buồn đấy.'], lac: 1 }],
  mai: [{ cx: 'vui', m: .5, s: .7 }, { cx: 'cuoi', m: .95, s: 3.4 }, { cx: 'vui', m: .7, s: 2 }],
  met: [{ cx: 'loLang', m: .8, s: 4.5, noi: ['Anh nghỉ một chút, uống ngụm nước đã nhé.'], gat: 1 }],
  dau: [{ cx: 'so', m: .6, s: .8 }, { cx: 'loLang', m: 1, s: 5, noi: ['Anh dừng lại ngay nhé, đau ở chỗ nào ạ?'] }],
  buon: [{ cx: 'loLang', m: .7, s: 4.5, noi: ['Có chuyện gì vậy anh, kể em nghe được không?'] }],
  hoi: [{ cx: 'suyTu', m: .9, s: 2.2 }, { cx: 'vui', m: .5, s: 3, noi: ['Câu này để em tìm hiểu thêm rồi trả lời anh nhé.'] }],
  tap: [{ cx: 'vui', m: .8, s: 5, noi: ['Mình bắt đầu nhé, nhớ giữ lưng thẳng và thở đều.'], gat: 1 }],
  dong: [{ cx: 'vui', m: .5, s: 2.5, noi: ['Dạ vâng ạ.'], gat: 2 }],
  tuChoi: [{ cx: 'toMo', m: .6, s: 3, noi: ['Vậy mình đổi bài khác nhé?'] }],
  la: [{ cx: 'ngoNgac', m: .9, s: 3.5, noi: ['Em chưa hiểu ý anh lắm, anh nói lại giúp em nhé.'] }],
  phienNhieu: [{ cx: 'khoChiu', m: .7, s: 1.2 }, { cx: 'buc', m: 1, s: 3.5, noi: ['Thôi mà anh, đừng chạm nữa.'], lac: 2 }],
  gianDoi: [{ cx: 'gian', m: 1, s: 4, lac: 2 }]
};
// tu khoa (bo dau) -> su kien, xet tu tren xuong
// cot 3: khi cau co dau thi xet dung chu co dau, vi bo dau de lan (dau/dau, dien/dien, dung/dung)
const TU = [['chui', /\b(ngu|do hoi|cam mom|khung|dien)\b/, /(ngu|đồ hâm|câm mồm|khùng|điên)(?!\p{L})/u], ['dau', /\b(dau (lung|goi|vai|co|chan|tay|qua|bung|dau)|chan thuong|bi dau|trat)\b/, /đau|chấn thương|bị trật/u], ['dong', /\b(dung roi|chinh xac)\b/, /đúng|chính xác/u], ['met', /\b(met|kiet suc|duoi|het hoi|chong mat)\b/], ['che', /\b(xau|do qua|te|chan qua|sai roi|khong giong)\b/], ['khen', /\b(dep|xinh|gioi|tuyet|dang yeu|de thuong|thich em|yeu em)\b/], ['camOn', /\b(cam on|cam ta|thank)/], ['tamBiet', /\b(tam biet|bye|hen gap|di day|di ngu)\b/], ['chao', /\b(chao|hello|hi|alo)\b/], ['mai', /\b(ha ha|haha|hihi|buon cuoi|ke chuyen cuoi|hai huoc)\b/], ['buon', /\b(buon|chan doi|ap luc|co don|stress)\b/], ['tap', /\b(tap|squat|nang ta|khoi dong|bat dau|chay bo|bai)\b/], ['tuChoi', /\b(khong|thoi|dung)\b.{0,12}$/, /(?<!\p{L})(không|thôi|đừng)(?!\p{L}).{0,12}$/u], ['dong', /\b(duoc|ok|oke|vang|dong y|u|uh)\b/], ['hoi', /\?|\b(sao|gi|the nao|bao nhieu|khi nao|o dau|ai|may|vi sao|co nen)\b/]];

// cham vao vung nao tren mat thi phan ung the nao
export const VUNG = {
  tran: { ten: 'Trán', b: [{ cx: 'ngoNgac', m: .95, s: 3.2 }] }, may: { ten: 'Lông mày', b: [{ cx: 'toMo', m: 1, s: 3 }] },
  mat: { ten: 'Mắt', b: [{ cx: 'so', m: .55, s: 1, nham: 1 }, { cx: 'loLang', m: .6, s: 1.8 }] }, mui: { ten: 'Mũi', b: [{ cx: 'khoChiu', m: .85, s: 1.3 }, { cx: 'vui', m: .85, s: 2.6 }] },
  ma: { ten: 'Má', b: [{ cx: 'xauHo', m: 1, s: 4 }] }, mieng: { ten: 'Miệng', b: [{ cx: 'ngacNhien', m: .9, s: 1.6 }, { cx: 'xauHo', m: .6, s: 2.4 }] },
  cam: { ten: 'Cằm', b: [{ cx: 'suyTu', m: 1, s: 3.2 }] }, tai: { ten: 'Tai', b: [{ cx: 'ngacNhien', m: .5, s: .6 }, { cx: 'cuoi', m: .9, s: 2.6 }] },
  co: { ten: 'Cổ', b: [{ cx: 'cuoi', m: 1, s: 3 }] }, toc: { ten: 'Tóc', b: [{ cx: 'hanhPhuc', m: 1, s: 3.8 }] }
};
/** p: diem cham luc nghi, mm, goc la giua hai mat ha xuong 37 mm (x: trai nhan vat, y: len, z: truoc) */
export function tenVung(p, luoi) {
  if (/^(toc|bui|soi)$/.test(luoi)) return 'toc'; const x = Math.abs(p.x), y = p.y;
  if (x > 60 && p.z < 32 && y > -30 && y < 55) return 'tai'; if (y < -82 || p.z < 25 && y < -30) return 'co'; if (y > 60) return 'tran'; if (y > 47) return x < 11 ? 'tran' : x < 58 ? 'may' : 'tai';
  if (y > 24 && x > 13 && x < 50) return 'mat'; if (x < 19 && y > -13) return 'mui'; if (x < 30 && y > -62 && y <= -13 && y < -30) return 'mieng'; if (y < -58 && x < 34) return 'cam'; return 'ma';
}

export class FacialBehaviorAdapter {
  /** mat: ket qua taoMat(). khiDoi(chu, ten): bao cho trang de hien loi noi, nut dang bat */
  constructor(T, canh, mat, { khiDoi = () => {} } = {}) {
    this.mat = mat; this.khiDoi = khiDoi; this.day = []; this.con = 0; this.cham_ = []; this.long = 0; this.muc = .35; this.im = 0; this.bat = true; this.nen = 'thuong';
    // luoi luc nghi gan theo xuong dau: ban tia re, khong phai tinh lai da theo xuong va hinh bieu cam
    const dau = mat.rig.xuong.head; this.dau = dau; this.bia = []; this.tia = new T.Raycaster(); this.T = T; this.tam = new T.Vector3();
    canh.traverse(o => { if (!o.isSkinnedMesh || !/^(mat|gay|toc|bui|soi)$/.test(o.name)) return; const h = o.skeleton.bones.indexOf(dau); if (h < 0) return; const g = new T.BufferGeometry(); g.setAttribute('position', o.geometry.attributes.position); g.setAttribute('uv', o.geometry.attributes.uv); g.setIndex(o.geometry.index); const m = new T.Mesh(g, new T.MeshBasicMaterial({ side: T.DoubleSide })); m.matrixAutoUpdate = false; m._nghi = new T.Matrix4().multiplyMatrices(o.skeleton.boneInverses[h], o.bindMatrix); m._ten = o.name; m._goc = o; this.bia.push(m);
      if (o.name === 'toc') try { const k = document.createElement('canvas'), N = 256; k.width = k.height = N; const x = k.getContext('2d', { willReadFrequently: true }); x.drawImage((o.userData.tex || o.material).map.image, 0, 0, N, N); const d = x.getImageData(0, 0, N, N).data; m._duc = u => d[(Math.min(N - 1, Math.max(0, Math.floor(u.y * N))) * N + Math.min(N - 1, Math.max(0, Math.floor(u.x * N)))) * 4 + 3] > 90; } catch { m._duc = () => false; } });   // mang toc trum ca mat, phan trong suot thi cho xuyen qua
  }
  /** x, y trong khoang -1..1 tren khung ve. Tra ve vung cham hoac null */
  chamTai(x, y, cam) {
    if (!this.bat) return null; this.dau.updateWorldMatrix(true, false); this.tia.setFromCamera(new this.T.Vector2(x, y), cam); let gan = null;
    for (const m of this.bia) { if (m._goc.visible === false) continue; m.matrixWorld.multiplyMatrices(this.dau.matrixWorld, m._nghi); for (const h of this.tia.intersectObject(m, false)) { if (m._ten === 'soi' && gan || m._duc && !m._duc(h.uv)) continue; if (!gan || h.distance < gan.distance) { gan = h; gan.m = m; } } }
    if (!gan) return null; const r = this.mat.rig, p = this.tam.copy(gan.point).applyMatrix4(gan.m.matrixWorld.clone().invert()).sub(r.doi).multiplyScalar(1000 / r.ti); const v = tenVung(p, gan.m._ten); if (v === 'co' && p.y < -135) return null; this.cham(v, p.x > 0 ? 1 : -1, p); return v;
  }
  cham(v, ben = 1, p = null) {
    const t = this.t || 0; this.cham_ = this.cham_.filter(x => t - x < 7); this.cham_.push(t); const n = this.cham_.length, V = VUNG[v];
    this.long += v === 'mat' || n > 4 ? -.12 : .06; this.im = 0;
    if (n >= 8) { this.chay_('gianDoi', 'Chạm liên tục'); this.cham_ = this.cham_.slice(-4); } else if (n >= 5) this.chay_('phienNhieu', 'Chạm nhiều lần'); else this.phat(V.b, V.ten);
    // liec ve cho vua cham, nghieng nhe dau ra
    if (p && !this.khoa) { this.mat.nhin.khoa = [Math.max(-16, Math.min(16, p.x * .22)), Math.max(-14, Math.min(12, (p.y - 37) * .16))]; this.khoa = .55; } this.mat.nghieng = -ben * (v === 'ma' || v === 'tai' || v === 'co' ? 5 : 1.5); this.lui = 1.2;
    if (V.b[0].nham) { this.mat.nham = [ben > 0 ? 1 : .15, ben > 0 ? .15 : 1]; this.nham = .7; }
  }
  /** cau nguoi dung go -> su kien */
  hieu(c) { const s = bo(c), t = c.toLowerCase().normalize('NFC'), co = s !== t; return (TU.find(([, r, d]) => co && d ? d.test(t) : r.test(s)) || ['la'])[0]; }
  nghe(c) { const k = this.hieu(c); this.im = 0; this.long += { khen: .25, camOn: .15, mai: .2, chao: .05, che: -.2, chui: -.45 }[k] || 0; this.phat([{ nghe: 1, s: .7 }, ...SU_KIEN[k]], ''); return k; }
  chay_(k, ten) { this.phat(SU_KIEN[k], ten); }
  phat(day, ten) { this.day = [...day]; this.ten = ten; this.con = 0; this.mat.noi.phat([]); this.buoc_(); }
  buoc_() {
    const b = this.day.shift(), M = this.mat; if (!b) { this.dang = false; M.nghe = this.ngheNen || 0; M.camXuc.nen = this.nen; M.camXuc.dat(this.nen, 1, { toc: .6 }); this.khiDoi('', null); return; }
    this.dang = true; this.con = b.s; M.nghe = b.nghe ? 1 : 0; const l = Math.max(-1, Math.min(1, this.long)); if (b.cx) M.camXuc.dat(b.cx, Math.max(.2, Math.min(1, b.m * (1 + .15 * (/vui|cuoi|hanhPhuc/.test(b.cx) ? l : -l)))), { toc: b.s < 1 ? 1.8 : 1.1 });
    let c = ''; if (b.noi) { c = chon(b.noi); this.con = Math.max(this.con, M.noi.doc(c) + .8); } if (b.gat) M.cuChi('gat', b.gat); if (b.lac) M.cuChi('lac', b.lac); this.khiDoi(c || this.ten || '', b.cx || null, !!c);
  }
  /** nen: cam xuc nguoi dung chon bang nut, tra ve do khi het phan ung */
  datNen(k) { this.nen = k; this.day = []; this.dang = false; this.mat.camXuc.nen = k; this.khiDoi('', null); }
  chay(dt) {
    this.t = (this.t || 0) + dt; this.long *= Math.exp(-dt / 40); const M = this.mat; if (this.dang && (this.con -= dt) <= 0) this.buoc_();
    if (this.khoa && (this.khoa -= dt) <= 0) { this.khoa = 0; M.nhin.khoa = null; } if (this.lui && (this.lui -= dt) <= 0) { this.lui = 0; M.nghieng = 0; } if (this.nham && (this.nham -= dt) <= 0) { this.nham = 0; M.nham = null; }
    // khong ai lam gi mot luc: tu doi net mat nhe theo tam trang
    if (this.dang || this.tat || M.noi.dang || this.nen !== 'thuong') this.im = 0; else if ((this.im += dt) > 14 + (this.ngau ??= Math.random() * 8)) { this.im = 0; this.ngau = null; this.phat([{ cx: this.long < -.3 ? 'buon' : chon(['toMo', 'suyTu', 'vui', 'vui']), m: .4, s: 3 }], ''); }
  }
}
