"""Bang so sanh + cham diem T1."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit; from fit import *
from PIL import Image, ImageDraw, ImageFont
SF = cv2.FaceRecognizerSF.create(os.environ['SFACE'], '')
def emb(im):
    im = cv2.copyMakeBorder(cv2.resize(im, (627, 627)), 60, 60, 60, 60, cv2.BORDER_REPLICATE); d = cv2.FaceDetectorYN.create(os.environ['YUNET'], '', im.shape[1::-1], .3).detect(im)[1]
    return None if d is None else SF.feature(SF.alignCrop(im, d[0])).copy()
def turn(p, deg): q = p.copy(); q[:3] = Ro.from_euler('z', -deg, degrees=True).as_rotvec(); return q
a, b = np.load(W+'/default.npz'), np.load(W+'/fitB.npz'); R = {}
for t, q in (('goc', a), ('khop', b)):
    fit.PF = q['pf']
    for v, p in (('truoc', q['pf']), ('nghieng', q['pl']), ('chech', turn(q['pf'], 40))): R[t, v] = render(q['X'], p, f'{W}/r.png', res=840, spp=16, color=True, LF=q['LF'])
R['xam'] = render(b['X'], b['pf'], W+'/r.png', res=840, spp=16); R['xam2'] = render(b['X'], turn(b['pf'], 40), W+'/r.png', res=840, spp=16)
rf, rl = (cv2.resize(ref[k], (840, 840), interpolation=cv2.INTER_AREA) for k in ('front', 'left'))
sc = {k: (None if e is None else round(float(SF.match(emb(rf), e, 0)), 3)) for k, e in dict(mat_trung_binh=emb(R['goc', 'truoc']), mat_da_khop=emb(R['khop', 'truoc']), da_khop_xam=emb(R['xam']), chech40=emb(R['khop', 'chech'])).items()}
fit.solve(a['X'], np.zeros(nw), a['pf'], a['pl'], a['LF'], free=False)
ms = {t: {k: (round(float(v), 2) if not isinstance(v, list) else v) for k, v in measure(q['X'], q['pf'], q['pl'], q['LF']).items()} for t, q in (('mat_trung_binh', a), ('mat_da_khop', b))}
json.dump(dict(sai_so_phan_tram_khoang_cach_hai_mat=ms, sface_so_voi_anh_chinh_dien=sc), open(OUT+'scores.json', 'w'), indent=1); print(json.dumps(ms)); print(sc)
C = lambda i: i[60:660, 130:730]
T = [('Ảnh mẫu', rf), ('3D trước khi khớp', R['goc', 'truoc']), ('3D sau khi khớp', R['khop', 'truoc']), ('3D sau khi khớp, không màu', R['xam']), ('Ảnh mẫu', rl), ('3D trước khi khớp', R['goc', 'nghieng']), ('3D sau khi khớp', R['khop', 'nghieng']), ('3D chếch 40° (chưa có ảnh đối chiếu)', R['khop', 'chech'])]
S = Image.new('RGB', (4*460+50, 2*510+10), 'white'); d = ImageDraw.Draw(S); ft = ImageFont.truetype(os.environ['FONT'], 21)
for i, (t, im) in enumerate(T):
    im = im[60:660, 100:700] if i >= 4 else C(im); x, y = 10+i % 4*470, 8+i//4*510; d.text((x+2, y), t, font=ft, fill=(25, 25, 35)); S.paste(Image.fromarray(cv2.cvtColor(cv2.resize(im, (460, 460), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)), (x, y+32))
S.save(OUT+'t1_so_sanh.jpg', quality=93)
