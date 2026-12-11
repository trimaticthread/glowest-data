# -*- coding: utf-8 -*-
"""Formata uymayan ürün fotoğraflarını beyaz zemine temiz kesip çıkarır (26.10.2026).

Kurulu skill'ler: ~/.claude/skills/bg-remover (rembg; BiRefNet / SAM), ~/.claude/skills/ai-image-upscaler (Real-ESRGAN).
Denemede en iyisi birefnet-general çıktı (rozet, yazı, krem lekesi, renkli zemin gidiyor); ürün kutunun önündeyse SAM + nokta,
sert siyah gölgede birefnet + koyu/doygunluksuz piksel temizliği.

    python analiz/80_rembg_isle.py <is.json> <cikti klasoru>
is.json: [{"ad": "...", "kaynak": "dosya", "yontem": "birefnet|sam|golge", "noktalar": [[x,y],...], "kutu": [x0,y0,x1,y1]}]
  kutu: (isteğe bağlı) işlemeden önce kaynaktan kesilecek bölge.
Adımlar: maske -> en büyük parça + ona yakın büyük parçalar, delikler doldurulur, kırıntılar atılır -> beyaz zemin ->
ürün sınırına kırp -> uzun kenar 1000 px altındaysa Real-ESRGAN x4 + Lanczos ile 2 kata büyüt.
"""
import sys, os, json, time
import numpy as np
from PIL import Image
from scipy import ndimage
from rembg import new_session, remove

_ses = {}
def ses(ad):
    if ad not in _ses:
        _ses[ad] = new_session(ad)
    return _ses[ad]


_sr = None
def buyut2(im):
    """Real-ESRGAN x4 (spandrel, CPU, parçalı) sonra Lanczos ile 2x'e indir: etiket yazıları keskinleşir, uydurma yok."""
    global _sr
    import torch
    from spandrel import ModelLoader
    if _sr is None:
        w = os.path.expanduser('~/.claude/skills/ai-image-upscaler/models/RealESRGAN_x4plus.pth')
        if not os.path.exists(w):
            import urllib.request
            os.makedirs(os.path.dirname(w), exist_ok=True)
            urllib.request.urlretrieve('https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth', w)
        _sr = ModelLoader().load_from_file(w).to('cuda' if torch.cuda.is_available() else 'cpu').eval()   # ekran kartı varsa saniyeler
    a = np.asarray(im.convert('RGB')).copy()
    H, W, _ = a.shape; t, ov, sc = 256, 24, 4
    out = np.zeros((H * sc, W * sc, 3), np.float32); acc = np.zeros((H * sc, W * sc, 1), np.float32)
    ys = sorted(set(list(range(0, H, t - ov)) + [max(0, H - t)])); xs = sorted(set(list(range(0, W, t - ov)) + [max(0, W - t)]))
    with torch.inference_mode():
        for y in ys:
            for x in xs:
                y1, x1 = min(y + t, H), min(x + t, W); y0, x0 = max(0, y1 - t), max(0, x1 - t)
                p = torch.from_numpy(a[y0:y1, x0:x1]).permute(2, 0, 1).unsqueeze(0).float().div_(255).to(next(_sr.model.parameters()).device)
                r = _sr(p).clamp_(0, 1)[0].permute(1, 2, 0).cpu().numpy()
                ph, pw = r.shape[:2]
                wy = np.minimum(np.arange(ph), np.arange(ph)[::-1]) + 1; wx = np.minimum(np.arange(pw), np.arange(pw)[::-1]) + 1
                f = np.minimum.outer(wy, wx).astype(np.float32)[..., None]
                out[y0 * sc:y0 * sc + ph, x0 * sc:x0 * sc + pw] += r * f; acc[y0 * sc:y0 * sc + ph, x0 * sc:x0 * sc + pw] += f
    up = Image.fromarray((out / np.maximum(acc, 1e-6) * 255 + 0.5).clip(0, 255).astype(np.uint8))
    return up.resize((W * 2, H * 2), Image.LANCZOS)


def temizle(alfa):
    """Maskede en büyük parçayı (ve ona oranla büyük parçaları) tutar, delikleri doldurur; gölge kırıntılarını atar."""
    a = np.asarray(alfa).astype(np.float32)
    b = a > 128
    lab, n = ndimage.label(b)
    if n == 0:
        return alfa
    boy = ndimage.sum(b, lab, range(1, n + 1))
    tut = np.isin(lab, [i + 1 for i, s in enumerate(boy) if s >= 0.08 * boy.max()])
    tut = ndimage.binary_fill_holes(tut)
    tut = ndimage.binary_dilation(tut, iterations=2)
    return Image.fromarray((a * tut).clip(0, 255).astype(np.uint8))


def isle(is_, cikti):
    im = Image.open(is_['kaynak']).convert('RGBA')
    z = Image.new('RGBA', im.size, (255, 255, 255, 255)); z.alpha_composite(im); im = z.convert('RGB')
    if is_.get('kutu'):
        im = im.crop(tuple(is_['kutu']))
    y = is_.get('yontem', 'birefnet')
    if y == 'sam':
        ist = [{'type': 'point', 'data': list(p), 'label': 1} for p in is_.get('noktalar', [])]
        if is_.get('dikdortgen'):   # ürünü çevreleyen kutu istemi: sahneli fotoğrafta tüm şişeyi alır
            ist = [{'type': 'rectangle', 'data': list(is_['dikdortgen']), 'label': 1}] + ist
        out = remove(im, session=ses('sam'), sam_prompt=ist)
    elif y == 'golge':
        # sert siyah gölge: alfa matlama ile yumuşak kenar; büyük koyu-renksiz parçalar (gölge) ve onlara 6 px yakın
        # koyu kenar pikselleri atılır (ürünün içindeki koyu yazılara dokunulmaz)
        out = remove(im, session=ses('birefnet-general'), alpha_matting=True, alpha_matting_foreground_threshold=240,
                     alpha_matting_background_threshold=15, alpha_matting_erode_size=8)
    else:
        out = remove(im, session=ses('birefnet-general'))
    a = out.split()[-1]
    if y == 'golge':
        h = np.asarray(im.convert('HSV')).astype(np.int16)
        koyu = (h[..., 2] < 50) & (h[..., 1] < 70)
        lab, n = ndimage.label(koyu)
        boy = ndimage.sum(koyu, lab, range(1, n + 1))
        golge = ndimage.binary_dilation(np.isin(lab, [i + 1 for i, b in enumerate(boy) if b > 500]), iterations=1)
        yakin = ndimage.binary_dilation(golge, iterations=6)
        aa = np.asarray(a).copy()
        aa[golge | (yakin & (h[..., 2] < 150))] = 0
        a = Image.fromarray(aa)
    a = temizle(a)
    out = im.convert('RGBA'); out.putalpha(a)
    bb = a.point(lambda v: 255 if v > 20 else 0).getbbox()
    w = Image.new('RGBA', out.size, (255, 255, 255, 255)); w.alpha_composite(out)
    p = 30
    r = w.convert('RGB').crop((max(0, bb[0] - p), max(0, bb[1] - p), min(out.size[0], bb[2] + p), min(out.size[1], bb[3] + p)))
    if max(r.size) < 700:
        r = buyut2(r)
    r.save(os.path.join(cikti, is_['ad'] + '.png'))
    return r.size


if __name__ == '__main__':
    isler = json.load(open(sys.argv[1], encoding='utf-8'))
    os.makedirs(sys.argv[2], exist_ok=True)
    for i in isler:
        t = time.time()
        try:
            print(i['ad'], i.get('yontem', 'birefnet'), isle(i, sys.argv[2]), '%.0fs' % (time.time() - t), flush=True)
        except Exception as e:
            print(i['ad'], 'HATA', e, flush=True)
