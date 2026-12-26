import numpy as np
from fit import DIST, C0, Ro
def unproj(p, px, py, depth):
    k = p[5]*DIST/(DIST+depth); Y = np.stack([(px-p[3])/k, depth, -(py-p[4])/k], -1); return Y @ Ro.from_rotvec(p[:3]).as_matrix()+C0
