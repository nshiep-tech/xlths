"""Doc ICT-FaceKit Light (MIT) -> cung dinh dang voi base.npz, doi xung hoa cac thanh phan hinh dang."""
import numpy as np, os, sys
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial import cKDTree
P = os.environ['ICT']
def V(n): return np.array([l.split()[1:4] for l in open(f'{P}/{n}.obj') if l.startswith('v ')], float)
def main(out):
    F = [[int(t.split('/')[0])-1 for t in l.split()[1:]] for l in open(P+'/generic_neutral_mesh.obj') if l.startswith('f ')]
    F = np.array([f if len(f) == 4 else [*f, f[-1]] for f in F if len(f) in (3, 4)])
    with ProcessPoolExecutor(4) as ex: A = list(ex.map(V, ['generic_neutral_mesh']+[f'identity{i:03d}' for i in range(100)]))
    T = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)*.01
    B = T(A[0]); D = np.array([T(a)-B for a in A[1:]]); n = len(B); S = np.array([-1, 1, 1])
    m = np.empty(n, int); 
    for a, b in ((0, 11248), (21451, 24591), (11248, 21451), (24591, n)): m[a:b] = a+cKDTree(B[a:b]).query(B[a:b]*S)[1]
    print('sai lech doi xung mm', np.linalg.norm(B[m]*S-B, axis=1)[:11248].max()*1000, 'kich thuoc', B[:11248].min(0), B[:11248].max(0), 'do lon mode', np.abs(D).max((1, 2))[[0, 1, 5, 20, 99]])
    B = (B+B[m]*S)/2; D = (D+D[:, m]*S)/2; r = lambda a, b: (np.arange(n) >= a) & (np.arange(n) < b); body = r(0, 11248)
    near = lambda i, d: body & (np.linalg.norm(B-B[i], axis=1) < d)
    e = [r(21451, 23021), r(23021, 24591)]
    if B[e[0], 0].mean() < 0: e = e[::-1]
    # vanh tai: phan nho ngang nhat cua DAU (bo vai), lay ben trai
    hd = body & (B[:, 2] > -.075) & (B[:, 1] > -.03); tip = np.where(hd)[0][B[hd, 0].argmax()]; lat = hd & (np.linalg.norm((B-B[tip])*[1.6, 1, 1], axis=1) < .045) & (B[:, 0] > B[tip, 0]-.022)
    print('tai', B[tip].round(3), 'cao', np.ptp(B[lat, 2]).round(3), 'rong', np.ptp(B[lat, 1]).round(3), lat.sum())
    np.savez(out, B=B, D=D.astype(np.float32), N=[f'id{i:03d}' for i in range(100)], F=F, **{'g_body': body, 'g_helper-l-eye': e[0], 'g_helper-r-eye': e[1], 'g_nose': near(4857, .022) , 'g_chin': near(966, .02), 'g_ears': body & lat & (B[:, 0] > 0)})
    print('lm', {k: B[i].round(3).tolist() for k, i in dict(chin8=966, nose=1401, n27=268, n33=2734, n8b=2199).items()})
if __name__ == '__main__': main(sys.argv[1])
