import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit
from fit import *
def sheet(tags, path, spp=16):
    R = [[cv2.resize(ref[k], (627, 627)) for k in ('front', 'quarter', 'left')]]
    for t in tags:
        q = np.load(f'{W}/{t}.npz'); X = q['X']; r = []; fit.PF = q['pf']
        for v, p in (('front', q['pf']), ('quarter', q['pq']), ('left', q['pl'])):
            im = render(X, p, f'{W}/{t}_{v}.png', spp=spp, color=True, LF=q['LF'])
            if v == 'left' and '-c' in sys.argv:
                C = contour(X, p)[0]/2; 
                for a in RC/2: cv2.circle(im, tuple(int(x) for x in a), 1, (0, 0, 255), -1)
            r.append(im)
        R.append(r)
    cv2.imwrite(path, np.vstack([np.hstack([r[i][60:470, 80:520] for r in R]) for i in (0, 1, 2)]))
if __name__ == '__main__': sheet([a for a in sys.argv[2:] if a != '-c'], sys.argv[1])
