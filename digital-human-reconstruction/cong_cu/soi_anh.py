"""Phong to mot o cua anh mau, ke luoi toa do pixel de doc moc bang mat.
   python cong_cu/soi_anh.py ra.png x,y,rong,cao [x,y,rong,cao ...]    (o cung co)   vd ban tay: 420,585,80,130 612,585,80,130"""
import sys, cv2, numpy as np
I = cv2.imread('t1_face/ref/body.png'); o = []
for a in sys.argv[2:]:
    x, y, w, h = map(int, a.split(',')); k = max(1, 1000//h); c = cv2.resize(I[y:y+h, x:x+w], None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4); c = np.clip((c.astype(float)-120)*1.5+110, 0, 255).astype(np.uint8)
    for i in range(0, h, 10): cv2.line(c, (0, i*k), (c.shape[1], i*k), (0, 120, 0), 1); cv2.putText(c, str(y+i), (2, i*k-2), 0, .45, (0, 0, 200), 1)
    for i in range(0, w, 10): cv2.line(c, (i*k, 0), (i*k, c.shape[0]), (150, 170, 150), 1); cv2.putText(c, str(x+i), (i*k+2, c.shape[0]-6), 0, .45, (0, 0, 200), 1)
    o.append(c)
cv2.imwrite(sys.argv[1], np.hstack(o))
