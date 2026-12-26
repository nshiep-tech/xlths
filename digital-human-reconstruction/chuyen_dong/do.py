"""Do chuyen dong bang PyTorch: truot chan, giat, nhay goc, xuyen san, gioi han goi, thang bang khi dung.
   python chuyen_dong/do.py khung.json"""
import sys, json, torch, numpy as np
F = json.load(open(sys.argv[1])); n = len(F); dt = F[1]['t']-F[0]['t']; T = lambda f: torch.tensor([f(x) for x in F], dtype=torch.float64); san = float(sys.argv[2]) if len(sys.argv) > 2 else 0
kq = {}
def truot(s):
    b = T(lambda x: x['P']['ball_'+s])[:, [0, 2]]; c = T(lambda x: float(x['cham'][s])) > .5; o = []; i = 0
    while i < n:
        if c[i]:
            j = i
            while j+1 < n and c[j+1]: j += 1
            if j-i > 4: o.append(float((b[i:j+1]-b[i]).norm(dim=1).max()))
            i = j+1
        else: i += 1
    return o
a, b = truot('l'), truot('r'); kq['truot_chan_cm_lon_nhat'] = max(a+b)*100; kq['so_lan_dat_chan'] = len(a+b)
q = {k: T(lambda x: x['L'][k]) for k in F[0]['L']}; w = {k: 2*torch.acos((v[1:]*v[:-1]).sum(1).abs().clamp(max=1))/dt*57.3 for k, v in q.items()}; k = max(w, key=lambda k: float(w[k].max())); kq['van_toc_goc_lon_nhat_do_giay'] = (k, round(float(w[k].max())), 'luc', round(F[int(w[k].argmax())]['t'], 2))
nh = {k: float((v[1:]-v[:-1]).abs().max()/dt) for k, v in w.items()}; k = max(nh, key=nh.get); kq['gia_toc_goc_lon_nhat'] = (k, round(nh[k]), 'luc', round(F[int((w[k][1:]-w[k][:-1]).abs().argmax())]['t'], 2))
P = lambda k: T(lambda x: x['P'][k]); h = P('head'); acc = (h[2:]-2*h[1:-1]+h[:-2])/dt**2; kq['gia_toc_dau_m_s2_p99'] = float(acc.norm(dim=1).quantile(.99)); kq['gia_toc_dau_max'] = (round(float(acc.norm(dim=1).max()), 1), 'luc', round(F[int(acc.norm(dim=1).argmax())]['t'], 2))
f = torch.cat([P('foot_l'), P('foot_r')]); kq['co_chan_thap_nhat_cm'] = float(f[:, 1].min())*100
for s in 'lr':
    u, v = P('calf_'+s)-P('thigh_'+s), P('foot_'+s)-P('calf_'+s); g = torch.acos((u*v).sum(1)/u.norm(dim=1)/v.norm(dim=1))*57.3; kq['goi_'+s+'_do'] = (round(float(g.min()), 1), round(float(g.max()), 1))
com = .5*P('spine_02')+.3*P('pelvis')+.1*P('head')+.05*P('calf_l')+.05*P('calf_r'); yen = T(lambda x: float(x['v'] < .01 and x['cham']['l'] and x['cham']['r'])) > .5; A, B = P('ball_l')*.5+P('foot_l')*.5, P('ball_r')*.5+P('foot_r')*.5; e = (com-(A+B)/2)[yen][:, [0, 2]].norm(dim=1); kq['trong_tam_lech_tam_chan_cm_khi_dung'] = float(e.max())*100
d = P('ball_l')[:, [0, 2]]-P('ball_r')[:, [0, 2]]; kq['hai_mui_chan_gan_nhat_cm'] = float(d.norm(dim=1).min())*100
for k, v in kq.items(): print(k, round(v, 2) if isinstance(v, float) else v)
