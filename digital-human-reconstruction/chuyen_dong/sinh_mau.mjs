// Sinh 100 giay di, dung, doi huong ngau nhien (co hat giong) bang dong.js lam mau cho bai hoc vat ly.
import fs from 'fs'; import { DongCo } from '../viewer_dong/dong.js';
const m = new DongCo(JSON.parse(fs.readFileSync('viewer_dong/clip.json'))), F = []; let h = 7; const R = () => (h = (h*16807)%2147483647)/2147483647; let k = 1;
for (let i = 0; i < 100*60; i++) { if (i/60 > k) { const a = R()*6.28, d = .5+R()*2; if (R() < .2) { m.dung(); k += 1+R(); } else { m.denDiem(m.x+Math.sin(a)*d, m.z+Math.cos(a)*d); k += 1.5+R()*3.5; } } m.update(1/60); if (i%2 === 0) F.push({ L: m.L, p: m.P.pelvis }); }
fs.writeFileSync(process.argv[2], JSON.stringify(F));
