"""Hoc bat chuoc chuyen dong nguoi that co vat ly (kieu DeepMimic) bang MuJoCo MJX + PPO viet bang JAX.
   Bien moi truong: GIO (so gio), N (so nhan vat song song), RA (thu muc ket qua). Dau vao: mau.npz, nguoi.xml."""
import os, time, json, functools; os.environ.setdefault('XLA_PYTHON_CLIENT_MEM_FRACTION', '.85')
import numpy as np, jax, jax.numpy as jp, mujoco, flax, flax.linen as nn, optax
from mujoco import mjx
T0 = time.time(); GIO = float(os.environ.get('GIO', 3)); N = int(os.environ.get('N', 2048)); RA = os.environ.get('RA', '.'); os.makedirs(RA, exist_ok=True); T, SUB, MB, EP = 20, 5, 8, 4; GA, LA = .97, .95; ghi = lambda *a: print(f'[{(time.time()-T0)/60:6.1f} ph]', *a, flush=True)
m = mujoco.MjModel.from_xml_path('nguoi.xml'); mx = mjx.put_model(m); Z = np.load('mau.npz'); TEN = [str(k) for k in Z['ten']]; nu = m.nu; ghi('thiet bi', jax.devices(), 'N', N)
# ---- mau: qpos, qvel, vi tri than, noi thanh mot mang
DT = 1/30; QP, QV, XP, KET, DAU = [], [], [], [], []; d = mujoco.MjData(m); o = 0
for k in TEN:
    q = Z[k].astype(np.float64); v = np.zeros((len(q), m.nv))
    for i in range(len(q)-1): mujoco.mj_differentiatePos(m, v[i], DT, q[i], q[i+1])
    v[-1] = v[-2]; x = []
    for a in q: d.qpos[:] = a; mujoco.mj_kinematics(m, d); x.append(d.xpos[1:].copy())
    QP.append(q); QV.append(v); XP.append(np.array(x)); DAU.append(o); o += len(q); KET.append(o)
QP, QV, XP = (jp.array(np.concatenate(a), jp.float32) for a in (QP, QV, XP)); DAU, KET = np.array(DAU), np.array(KET); hop = np.concatenate([np.arange(a, b-12) for a, b in zip(DAU, KET)])
tl = {'di_tu_do': .35}; w = np.concatenate([np.full(b-12-a, (tl.get(k, 1)*max(1, 6/((b-a)/30)))) for k, a, b in zip(TEN, DAU, KET)]); HOP = jp.array(hop); CW = jp.array(np.cumsum(w/w.sum()), jp.float32); cuoi = np.zeros(o, int)
for a, b in zip(DAU, KET): cuoi[a:b] = b-9
CUOI = jp.array(cuoi)
def qi(q, v): w_, u = q[0], -q[1:]; t = 2*jp.cross(u, v); return v+w_*t+jp.cross(u, t)
def yaw(q): return jp.arctan2(2*(q[0]*q[3]+q[1]*q[2]), 1-2*(q[2]**2+q[3]**2))
def rz(a, v): c, s = jp.cos(a), jp.sin(a); return jp.stack([c*v[..., 0]+s*v[..., 1], -s*v[..., 0]+c*v[..., 1]], -1)
wr = lambda a: jp.arctan2(jp.sin(a), jp.cos(a))
def quan_sat(dx, i, off):
    """trang thai trong he quy chieu nguoi + mau 1, 3, 8 khung toi"""
    q, v = dx.qpos, dx.qvel; h = yaw(q[3:7]); o = [q[2:3], qi(q[3:7], jp.array([0, 0, 1.])), rz(h, v[:3]), v[2:3], v[3:6]*.3, q[7:]-QP[i, 7:], v[6:]*.08]
    for k in (1, 3, 8): r = QP[i+k]; o += [rz(h, r[:2]+off-q[:2]), r[2:3]-q[2:3], (lambda e: jp.stack([jp.sin(e), jp.cos(e)]))(yaw(r[3:7])-h), rz(h, QV[i+k, :2]), qi(r[3:7], jp.array([0, 0, 1.])), r[7:]]
    return jp.concatenate(o)
def dat(key):
    k1, k2, k3 = jax.random.split(key, 3); i = HOP[jp.clip(jp.searchsorted(CW, jax.random.uniform(k1)), 0, len(HOP)-1)]; q = QP[i].at[7:].add(.02*jax.random.normal(k2, (nu,))); dx = mjx.make_data(mx).replace(qpos=q, qvel=QV[i]+.05*jax.random.normal(k3, (m.nv,))); return mjx.forward(mx, dx), i
def buoc(dx, i, off, a, key):
    tgt = QP[i+1, 7:]+.5*jp.clip(a, -2, 2); f = lambda s, _: (mjx.step(mx, s), None); dx = dx.replace(ctrl=tgt)
    k1, k2 = jax.random.split(key); xo = jax.random.uniform(k1) < .008; dx = dx.replace(qvel=dx.qvel.at[:2].add(xo*jax.random.uniform(k2, (2,), minval=-.5, maxval=.5)))            # thinh thoang bi xo nhe
    dx, _ = jax.lax.scan(f, dx, None, SUB); i = i+1; r = QP[i]; q = dx.qpos; h, hr = yaw(q[3:7]), yaw(r[3:7]); eg = wr(h-hr)
    ep = jp.sum((q[7:]-r[7:])**2); ev = jp.sum((dx.qvel[6:]-QV[i, 6:])**2); X = dx.xpos[1:]; A, B = X-q[:3], XP[i]-r[:3]; ek = jp.sum((jp.c_[rz(h, A[:, :2]), A[:, 2:]]-jp.c_[rz(hr, B[:, :2]), B[:, 2:]])**2, 1); ex = jp.sum((q[:2]-r[:2]-off)**2); ez = (q[2]-r[2])**2; el = jp.sum((dx.qvel[:3]-QV[i, :3])**2)
    rw = .35*jp.exp(-1.5*ep)+.1*jp.exp(-.02*ev)+.2*jp.exp(-25*ek.mean())+.2*jp.exp(-6*ex-20*ez-4*eg**2)+.15*jp.exp(-1.2*el)-.004*jp.sum(a**2)
    nga = (jp.abs(q[2]-r[2]) > .28) | (ek.max() > .3) | (ex > 1.) | (jp.abs(eg) > 1.2) | jp.any(jp.isnan(q)); return dx, i, jp.where(nga, 0., jp.nan_to_num(rw)), nga, i >= CUOI[i-1]
class Mang(nn.Module):
    @nn.compact
    def __call__(s, x):
        a = x; c = x
        for h in (512, 256, 128): a = nn.elu(nn.Dense(h)(a))
        for h in (512, 256, 128): c = nn.elu(nn.Dense(h)(c))
        return nn.Dense(nu, kernel_init=nn.initializers.variance_scaling(.01, 'fan_in', 'uniform'))(a), nn.Dense(1)(c)[..., 0], s.param('ls', lambda k: jp.full((nu,), -1.6))
net = Mang(); lp = lambda a, mu, ls: jp.sum(-.5*((a-mu)/jp.exp(ls))**2-ls, -1); key = jax.random.PRNGKey(0); vdat, vbuoc, vqs = jax.vmap(dat), jax.vmap(buoc), jax.vmap(quan_sat)
dx, i = jax.jit(vdat)(jax.random.split(key, N)); off = jp.zeros((N, 2)); no = vqs(dx, i, off).shape[1]; P = net.init(key, jp.zeros((1, no))); opt = optax.chain(optax.clip_by_global_norm(1.), optax.inject_hyperparams(optax.adam)(learning_rate=3e-4)); S = opt.init(P); ghi('quan sat', no, 'hanh dong', nu)
chuan = dict(m=jp.zeros(no), v=jp.ones(no), n=jp.array(1e-4)); nz = lambda c, o: jp.clip((o-c['m'])/jp.sqrt(c['v']+1e-5), -8, 8)
def vong(st, _):
    dx, i, off, key, P, ch, dai = st; key, k1, k2, k3 = jax.random.split(key, 4); o = vqs(dx, i, off); mu, v, ls = net.apply(P, nz(ch, o)); a = mu+jp.exp(ls)*jax.random.normal(k1, mu.shape); dx, i, r, nga, het = vbuoc(dx, i, off, a, jax.random.split(k2, N)); ds = nga | het
    v2 = net.apply(P, nz(ch, jp.nan_to_num(vqs(dx, i, off))))[1]; dn, i_n = vdat(jax.random.split(k3, N)); ch_ = lambda x, y: jp.where(ds.reshape((-1,)+(1,)*(x.ndim-1)), y, x) if x.ndim and x.shape[0] == N else x; dx = jax.tree.map(ch_, dx, dn); i = jp.where(ds, i_n, i); off = jp.where(ds[:, None], 0., off); dai2 = jp.where(ds, 0, dai+1)
    return (dx, i, off, key, P, ch, dai2), dict(o=o, a=a, l=lp(a, mu, ls), v=v, v2=v2, r=r, nga=nga, ds=ds, dai=dai)
def lo(P, ch, b): mu, v, ls = net.apply(P, nz(ch, b['o'])); l = lp(b['a'], mu, ls); ra = jp.exp(l-b['l']); A = (b['A']-b['A'].mean())/(b['A'].std()+1e-6); return -jp.minimum(ra*A, jp.clip(ra, .8, 1.2)*A).mean()+.5*((v-b['R'])**2).mean()-.002*ls.sum(), ((b['l']-l).mean())
@jax.jit
def lap(P, S, ch, dx, i, off, key, dai):
    (dx, i, off, key, _, _, dai), B = jax.lax.scan(vong, (dx, i, off, key, P, ch, dai), None, T); dl = B['r']+GA*jp.where(B['nga'], 0, B['v2'])-B['v']
    def g(c, x): c = x[0]+GA*LA*(1-x[1])*c; return c, c
    _, A = jax.lax.scan(g, jp.zeros(N), (dl, B['ds'].astype(jp.float32)), reverse=True); B['A'] = A; B['R'] = A+B['v']; F = {k: B[k].reshape((-1,)+B[k].shape[2:]) for k in ('o', 'a', 'l', 'A', 'R')}; ok = jp.isfinite(F['o']).all(1); F['o'] = jp.nan_to_num(F['o']); F['A'] = jp.where(ok, F['A'], 0); F['R'] = jp.where(ok, F['R'], 0)
    def ep(c, k):
        P, S = c; p = jax.random.permutation(k, N*T).reshape(MB, -1)
        def mb(c, j): P, S = c; (l, kl), gr = jax.value_and_grad(lo, has_aux=True)(P, ch, {k: x[j] for k, x in F.items()}); u, S = opt.update(gr, S); return (optax.apply_updates(P, u), S), kl
        return jax.lax.scan(mb, (P, S), p)
    key, k = jax.random.split(key); (P, S), kl = jax.lax.scan(ep, (P, S), jax.random.split(k, EP)); kl = jp.abs(kl).mean(); hp = S[1].hyperparams; hp['learning_rate'] = jp.clip(jp.where(kl > .02, hp['learning_rate']/1.4, jp.where(kl < .007, hp['learning_rate']*1.4, hp['learning_rate'])), 2e-5, 1e-3)
    mo, vo, n = F['o'].mean(0), F['o'].var(0), 1.*N*T; nt = ch['n']+n; de = mo-ch['m']; ch = dict(m=ch['m']+de*n/nt, v=(ch['v']*ch['n']+vo*n+de**2*ch['n']*n/nt)/nt, n=jp.minimum(nt, 5e7)); return P, S, ch, dx, i, off, key, dai, dict(thuong=B['r'].mean(), nga=B['nga'].mean(), kl=kl, lr=hp['learning_rate'], std=jp.exp(P['params']['ls']).mean())
def luu(): np.savez(RA+'/chinh_sach.npz', **{'/'.join(k): np.array(v) for k, v in flax.traverse_util.flatten_dict(P['params']).items()}, m=np.array(chuan['m']), v=np.array(chuan['v']))
dai = jp.zeros(N, int); NK = []; it = 0; gan = time.time()
while time.time()-T0 < GIO*3600:
    P, S, chuan, dx, i, off, key, dai, L = lap(P, S, chuan, dx, i, off, key, dai); it += 1
    if it == 1 or it % 50 == 0 or os.environ.get('THU'): L = {k: float(v) for k, v in L.items()}; NK.append(dict(it=it, buoc=it*N*T, ph=(time.time()-T0)/60, **L)); ghi(it, f'{it*N*T/1e6:.1f}M buoc', {k: round(v, 5) for k, v in L.items()}); json.dump(NK, open(RA+'/tien_trinh.json', 'w'))
    if time.time()-gan > 600: luu(); gan = time.time()
    if os.environ.get('THU') and it >= int(os.environ['THU']): break
luu(); ghi('huan luyen xong')
# ---- kiem tra: chay tung doan, khong nhieu, so voi khong co chinh sach
def chay(chs):
    def mot(a0, n):
        d0 = mjx.forward(mx, mjx.make_data(mx).replace(qpos=QP[a0], qvel=QV[a0]))
        def f(c, _): dx, i = c; mu = net.apply(P, nz(chuan, quan_sat(dx, i, jp.zeros(2))[None]))[0][0]*chs; dx = dx.replace(ctrl=QP[i+1, 7:]+.5*jp.clip(mu, -2, 2)); dx, _ = jax.lax.scan(lambda s, _: (mjx.step(mx, s), None), dx, None, SUB); return (dx, i+1), dx.qpos
        return jax.lax.scan(f, (d0, a0), None, n)[1]
    return jax.jit(mot, static_argnums=1)
out, KQ = {}, {}
for ten, chs in (('co_hoc', 1.), ('khong_hoc', 0.)):
    f = chay(chs)
    for k, a, b in zip(TEN, DAU, KET):
        n = int(min(b-a-10, 900 if not os.environ.get('THU') else 20)); q = np.array(f(jp.array(int(a)), n)); r = np.array(QP[a+1:a+1+n]); xau = (np.abs(q[:, 2]-r[:, 2]) > .28) | ~np.isfinite(q).all(1); s = int(xau.argmax()) if xau.any() else n; KQ[f'{ten}/{k}'] = dict(dung_vung_giay=round(s/30, 1), tong_giay=round(n/30, 1), lech_khop_do=round(float(np.abs(q[:max(s, 1), 7:]-r[:max(s, 1), 7:]).mean()*57.3), 1), lech_cho_cm=round(float(np.linalg.norm(q[:max(s, 1), :2]-r[:max(s, 1), :2], axis=1).mean()*100), 1)); ghi(ten, k, KQ[f'{ten}/{k}']); out[f'{ten}__{k}'] = q.astype(np.float32)
np.savez_compressed(RA+'/chuyen_dong.npz', **out); json.dump(KQ, open(RA+'/kiem_tra.json', 'w'), indent=1); ghi('xong')
