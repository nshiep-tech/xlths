// Kich ban co dinh de do: dung, di, doi huong giua chung, dung dot ngot, quay sau, di tiep.
import fs from 'fs'; import { DongCo } from '../viewer_dong/dong.js';
const c = JSON.parse(fs.readFileSync('viewer_dong/clip.json')), m = new DongCo(c, +(process.argv[3] || 0)), dt = 1/60, F = [];
const K = [[1, () => m.denDiem(0, 2.5)], [3.2, () => m.denDiem(1.8, 1.2)], [5.6, () => m.dung()], [6.8, () => m.denDiem(-1.2, -.6, 0)], [13.5, () => m.quayVe(Math.PI)], [16, () => m.denDiem(-1.2, -1.6)]]; let i = 0;
for (let t = 0; t < 19; t += dt) { while (i < K.length && t >= K[i][0]) K[i++][1](); m.update(dt); F.push({ t, P: { ...m.P }, L: { ...m.L }, cham: { ...m.cham }, v: m.v, w: m.w, yaw: m.yaw }); }
fs.writeFileSync(process.argv[2], JSON.stringify(F)); console.log('khung', F.length, 'cuoi', m.x.toFixed(3), m.z.toFixed(3), m.yaw.toFixed(2));
