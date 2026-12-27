"""Dat lai ban tay theo moc khop ngon doc tren anh truoc (do sau long ban tay - mu ban tay) va anh nghieng (truoc - sau).
Truc: t doc ban tay tu co tay, sx toa do ngang anh nghieng, n phia mu ban tay. Don vi pixel anh, 1 px = 1,45 mm."""
import numpy as np
MOC = dict(index=[(44.5, 664.5, 5.8), (65, 666.5, 3.2), (83, 666, 1.6), (98.5, 665.5, 1.0)], middle=[(45, 671.5, 7), (66, 673, 4.6), (83, 672, .8), (94.5, 670.5, -.6)], ring=[(43.5, 678.3, 6), (61, 678.6, 3.4), (76, 676.6, -.8), (87, 674.4, -2.4)],
    pinky=[(41, 684, 4.2), (54, 683.3, 1.6), (64.5, 681.6, -1.2), (75, 679.6, -2.8)], thumb=[(12, 656.5, -3), (37, 651, -6.6), (51.5, 651.6, -7), (68, 651.6, -5)])
DAY = dict(index=1.22, middle=1.2, ring=1.2, pinky=1.16, thumb=1.12)     # be ngang ngon so voi luoi goc
A2 = np.array([.355, .935]); N2 = np.array([.935, -.355])                # huong doc va huong mu ban tay tren anh truoc
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def quay(u, v):
    c = np.cross(u, v); K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]]); return np.eye(3)+K+K@K/(1+u@v)
def dat_lai(V, H, W, names, S, SX, cx, r2z):
    ix = names.index; V, H = V.copy(), H.copy(); V0, H0 = V.copy(), H.copy(); D = np.zeros_like(V); tong = np.zeros(len(V)); K = {}
    for sd, sg in (('_l', 1), ('_r', -1)):
        o = np.array([(440-cx)*S, (665.5-SX)*S, r2z(603)]); m = np.array([sg, 1, 1.]); ax = np.array([A2[0], 0, -A2[1]]); nx = np.array([N2[0], 0, -N2[1]]); ey = np.array([0, 1., 0])
        toi = lambda t, sx, n: (o+S*(t*ax+n*nx+(sx-665.5)*ey))*m; ve = lambda P: ((P*m-o)@np.stack([ax, ey, nx], 1))/S
        def ban(P):                                           # mu va long ban tay: thu hep dan tu co tay toi khop ngon
            q = ve(P); k = ss(2, 42, q[:, 0]); y = q[:, 1]+665.5; y = y+k*(6.4+(y-667.8)*-.33); n = q[:, 2]+k*1.6; return np.stack([toi(*r) for r in np.c_[q[:, 0]+3.2*k, y, n]])
        w = W[:, ix('hand'+sd)]; i = np.flatnonzero(w > 0); D[i] += w[i, None]*(ban(V0[i])-V0[i])
        for f, mc in MOC.items():
            T = [toi(*q) for q in mc]; J = [H0[ix(f'{f}_0{k}{sd}')] for k in (1, 2, 3)]; u = J[2]-J[1]; u /= np.linalg.norm(u); s = W[:, ix(f'{f}_03{sd}')] > .5; J.append(J[2]+u*((V0[s]-J[2])@u).max())
            for k in range(3):
                a, b = J[k], J[k+1]; c, d = T[k], T[k+1]; L, L2 = np.linalg.norm(b-a), np.linalg.norm(d-c); u, v = (b-a)/L, (d-c)/L2; M = quay(u, v)@(DAY[f]*np.eye(3)+(L2/L-DAY[f])*np.outer(u, u)); j = ix(f'{f}_0{k+1}{sd}'); w = W[:, j]; i = np.flatnonzero(w > 0); D[i] += w[i, None]*((V0[i]-a)@M.T+c-V0[i]); H[j] = c
            K[f+sd] = np.array(T)
        K['nx'+sd] = nx*m; K['ax'+sd] = ax*m
    V = V0+D
    # khop ban ngon goc len, gan duoi noi nhe tren mu ban tay
    for sd in ('_l', '_r'):
        n, a = K['nx'+sd], K['ax'+sd]; wh = W[:, [i for i, q in enumerate(names) if q.endswith(sd) and any(k in q for k in ('hand', 'index', 'middle', 'ring', 'pinky'))]].sum(1)
        for f, h in (('index', 1.5), ('middle', 1.7), ('ring', 1.3), ('pinky', 1.2)):
            c = K[f+sd][0]; q = V-c; t = q@a; y = q[:, 1]; up = ss(0, 4*S, q@n)*wh; w0 = H[ix('hand'+sd)][1]; yt = y-np.clip(-t/(44*S), 0, 1)*(w0-c[1])*.75
            V += ((np.exp(-(t/(4.2*S))**2-(y/(3.0*S))**2)*h+.55*np.exp(-(yt/(1.5*S))**2)*ss(-32*S, -14*S, t)*ss(3*S, -4*S, t))*up*1e-3)[:, None]*n
            c = K[f+sd][1]; q = V-c; V += (np.exp(-((q@a)/(3*S))**2-(q[:, 1]/(3*S))**2)*.7e-3*ss(0, 3*S, q@n)*wh)[:, None]*n
    return V, H, K
def nep_ngon(p, n, K, S):
    """nep nhan mu khop giua, khop dau ngon va da ung hong quanh khop -> (nep, hong) trong [0, 1]"""
    e = np.zeros(p.shape[:2]); h = np.zeros(p.shape[:2]); mm = 1e-3
    for sd in ('_l', '_r'):
        nx = K['nx'+sd]
        for f in MOC:
            T = K[f+sd]; g = nx if f != 'thumb' else nx*.5+np.array([0, -.85, 0])
            for k, manh in ((0, 0), (1, 1), (2, .35)):
                c = T[k]; u = T[k+1]-c; u /= np.linalg.norm(u); q = p-c; t = q@u; d = np.linalg.norm(q-t[..., None]*u, axis=2); m = d < 13*mm
                if not m.any(): continue
                up = ss(.1, .6, n@(g/np.linalg.norm(g)))*m; b = q[..., 1]; w = np.exp(-(b/(4.5*mm))**2)
                h = np.maximum(h, up*np.exp(-(t/((7 if k == 0 else 5)*mm))**2)*(1 if k else .8)*np.exp(-(b/(6*mm))**2))
                if manh:
                    for o_, a in ((-2.2, .55), (-.6, 1), (1.1, .8), (2.6, .45)): e = np.maximum(e, manh*a*up*w*np.exp(-((t-o_*mm-.06*np.abs(b)*np.sign(o_))/(.42*mm))**2))
                    e = np.maximum(e, .5*manh*ss(.1, .6, -n@(g/np.linalg.norm(g)))*m*np.exp(-(t/(.5*mm))**2))        # duong gap mat trong
    return e, h
