"""Gop dong.js vao index.html cua trang di lai de dua len artifact.  python cong_cu/gop_trang.py ra/index.html
   Kem voi nguoi.glb, clip.json, dien.json trong viewer_dong/."""
import re, sys
d = 'viewer_dong/'; s = open(d+'index.html').read(); e = open(d+'dong.js').read(); i = "import { DongCo, xuongPhu, Q } from './dong.js';\n"; assert s.count(i) == 1 and s.count('const $ = s =>') == 1
open(sys.argv[1], 'w').write(s.replace(i, '').replace('const $ = s =>', 'const { DongCo, xuongPhu, Q } = (() => {\n'+re.sub(r'^export ', '', e, flags=re.M)+'\nreturn { DongCo, xuongPhu, Q }; })();\nconst $ = s =>'))
