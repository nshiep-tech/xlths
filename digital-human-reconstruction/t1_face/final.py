import cv2, numpy as np, os, json
from PIL import Image, ImageDraw, ImageFont
W = os.environ['T1_WORK']; O = os.path.dirname(os.path.abspath(__file__))+'/out/'; sf = cv2.FaceRecognizerSF.create(os.environ['SFACE'], '')
def e(p):
    i = cv2.copyMakeBorder(cv2.resize(cv2.imread(p), (640, 640)), 60, 60, 60, 60, cv2.BORDER_REPLICATE); d = cv2.FaceDetectorYN.create(os.environ['YUNET'], '', i.shape[1::-1], .3).detect(i)[1]; return None if d is None else sf.feature(sf.alignCrop(i, d[0])).copy()
R = lambda v: f't1_face/ref/{v}.png'; L = lambda v: f'{W}/look_{v}.png'; m = lambda a, b: None if a is None or b is None else round(float(sf.match(a, b, 0)), 3)
s = {'3D truoc ~ anh truoc': m(e(L('front')), e(R('front'))), '3D chech ~ anh chech': m(e(L('quarter')), e(R('quarter'))), '3D goc moi phai 40 ~ anh truoc': m(e(L('-40')), e(R('front'))), '3D goc moi trai 55 ~ anh chech': m(e(L('55')), e(R('quarter'))), 'moc: anh truoc ~ anh chech': m(e(R('front')), e(R('quarter')))}; print(s); json.dump(s, open(O+'scores_look.json', 'w'), indent=1)
T = [('Ảnh mẫu: trước', R('front')), ('Ảnh mẫu: chếch', R('quarter')), ('Ảnh mẫu: nghiêng', R('left')), ('3D: trước', L('front')), ('3D: chếch', L('quarter')), ('3D: nghiêng', L('left')), ('3D: chếch phải 40° (góc mới)', L('-40')), ('3D: chếch trái 55° (góc mới)', L('55'))]
S = Image.new('RGB', (4*0+3*560+40, 3*600+10), 'white'); d = ImageDraw.Draw(S); f = ImageFont.truetype(os.environ['FONT'], 24)
for i, (t, p) in enumerate(T): x, y = 10+i % 3*570, 8+i//3*600; d.text((x+2, y), t, font=f, fill=(25, 25, 35)); S.paste(Image.open(p).convert('RGB').resize((560, 560), Image.LANCZOS), (x, y+34))
S.save(O+'t1b_so_sanh.jpg', quality=92)
