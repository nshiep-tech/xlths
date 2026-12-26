"""Cham: goc giau (khong dung anh chech de lay mau) va cac goc moi; dung bang so sanh + video xoay."""
from grid_render import *
from PIL import Image, ImageDraw, ImageFont
import json
sf = cv2.FaceRecognizerSF.create(os.environ['SFACE'], '')
def e(i): i = cv2.copyMakeBorder(cv2.resize(i, (640, 640)), 60, 60, 60, 60, cv2.BORDER_REPLICATE); d = cv2.FaceDetectorYN.create(os.environ['YUNET'], '', i.shape[1::-1], .3).detect(i)[1]; return None if d is None else sf.feature(sf.alignCrop(i, d[0])).copy()
G = lambda n: cv2.imread(f'{W}/gr{n}.png'); m = lambda a, b: None if a is None or b is None else round(float(sf.match(a, b, 0)), 3); rq, rf = e(ref['quarter']), e(ref['front'])
s = {'giau anh chech: luoi dung lai ~ anh chech that': m(e(G('quarter_quarter')), rq), 'moc: anh truoc ~ anh chech': m(rf, rq), 'goc moi trai 45 ~ anh chech': m(e(G('_45')), rq), 'goc moi phai 30 ~ anh truoc': m(e(G('_-30')), rf), 'goc moi trai 12 ~ anh truoc': m(e(G('_12')), rf)}; print(s)
O = os.path.dirname(os.path.abspath(__file__))+'/out/'; json.dump(s, open(O+'scores_grid.json', 'w'), indent=1, ensure_ascii=False)
T = [('Ảnh mẫu: trước', ref['front']), ('Ảnh mẫu: chếch', ref['quarter']), ('Ảnh mẫu: nghiêng', ref['left']), ('Lưới: trước', G('_front')), ('Lưới: dựng lại khi GIẤU ảnh chếch', G('quarter_quarter')), ('Lưới: nghiêng', G('_left')), ('Góc mới: trái 45°', G('_45')), ('Góc mới: phải 30°', G('_-30')), ('Góc mới: trái 65°', G('_65'))]
S = Image.new('RGB', (1750, 1810), 'white'); d = ImageDraw.Draw(S); f = ImageFont.truetype(os.environ['FONT'], 24)
for i, (t, p) in enumerate(T): x, y = 10+i % 3*580, 8+i//3*600; d.text((x+2, y), t, font=f, fill=(25, 25, 35)); S.paste(Image.fromarray(cv2.resize(p, (560, 560), interpolation=3)[..., ::-1]), (x, y+34))
S.save(O+'luoi_so_sanh.jpg', quality=92)
fr = [shade(view(a), a)[:1254, :1254] for a in np.linspace(-80, 80, 41)]; vw = cv2.VideoWriter(W+'/x.mp4', cv2.VideoWriter_fourcc(*'mp4v'), 20, (720, 720))
for k in range(2):
    for i in fr+fr[::-1]: vw.write(cv2.resize(i, (720, 720), interpolation=3))
vw.release()
