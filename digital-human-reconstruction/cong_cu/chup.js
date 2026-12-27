// Chup trang xem bang Chromium that, ghep thanh mot anh.  node cong_cu/chup.js nguoi|dong mo_hinh.glb ra.png
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'); const [, , loai, glb, ra] = process.argv, G = path.resolve(__dirname, '..'), Z = { q: 0, r: 0, c: 0, h: 0 };
const NG = [[25, { q: 1 }], [90, { q: 1 }], [145, { q: 1 }], [180, { q: 1 }], [0, { r: 1 }], [180, { r: 1 }], [0, {}], [35, {}], [90, {}], [180, {}], [20, { h: 1 }], [60, { h: 1, c: 1 }]];
// ten doan, [giay, goc may] ; 'den' = di toi diem
const DG = [['den', 1.2, 90], ['den', 1.45, 90], ['chay', .7, 90], ['chay', 1.05, 90], ['vong', 1, 60], ['vong', 1.6, 60], ['vot', .8, 90], ['vot', 1.15, 90], ['nhay', 1.5, 60], ['nhay', 1.85, 60], ['nhay', 2.2, 60], ['nhay', 2.6, 60]];
(async () => { const b = await chromium.launch({ ...(!fs.existsSync(chromium.executablePath()) && fs.existsSync('/opt/pw-browsers/chromium') ? { executablePath: '/opt/pw-browsers/chromium' } : {}), args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] }), kq = [], ds = loai === 'nguoi' ? NG : DG;
  const lam = async k => { const p = await b.newPage({ viewport: { width: 420, height: 800 } }); p.on('pageerror', e => console.log('LOI TRANG', e.message));
    await p.addInitScript(() => { window.requestAnimationFrame = f => setTimeout(() => f(performance.now()), 350); });      // ve thua lai cho do nang may
    await p.route('**/*', r => { const u = r.request().url(), f = u.includes('three@0.180.0/') ? G + '/viewer/node_modules/three/' + u.split('three@0.180.0/')[1] : u.includes('springbone@3.7.0/') ? G + '/viewer/node_modules/@pixiv/three-vrm-springbone/' + u.split('springbone@3.7.0/')[1] : u.endsWith('nguoi.glb') ? path.resolve(glb) : `${G}/viewer_${loai}/` + (new URL(u).pathname.slice(1) || 'index.html'); if (!fs.existsSync(f)) return r.fulfill({ status: 404 }); r.fulfill({ body: fs.readFileSync(f), contentType: { '.js': 'text/javascript', '.json': 'application/json', '.html': 'text/html', '.glb': 'model/gltf-binary' }[path.extname(f)] }); });
    await p.goto('http://x.test/'); await p.waitForFunction(() => window.__pose || window.__dien, null, { timeout: 50000 });
    for (let i = k; i < ds.length; i += 3) { const v = ds[i];
      if (loai === 'nguoi') await p.evaluate(([a, o]) => { __go(a); __pose(o); }, [v[0], { ...Z, ...v[1] }]);
      else await p.evaluate(([t, s, a]) => { window.__dung = true; Object.assign(__m, { x: 0, z: 0, yaw: 0, v: 0 }); __body(1 / 60); t === 'den' ? __den(0, 3) : __dien(t); for (let i = 0; i < s * 60; i++) __body(1 / 60); __go(a); }, v);
      await p.waitForTimeout(900); kq[i] = (await p.locator('#stage').screenshot()).toString('base64'); } await p.close(); };
  await Promise.all([0, 1, 2].map(lam)); const p = await b.newPage({ viewport: { width: 1680, height: 100 } });
  await p.setContent('<body style="margin:0;display:grid;grid-template-columns:repeat(4,1fr)">' + kq.map(x => `<img style="width:100%" src="data:image/png;base64,${x}">`).join('')); await p.waitForTimeout(500); await p.screenshot({ path: ra, fullPage: true }); await b.close(); console.log('chup', ra); })();
