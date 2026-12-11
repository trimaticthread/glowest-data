# -*- coding: utf-8 -*-
"""Formata uymayan ürün fotoğraflarını yerel FLUX.1 Kontext ile (Gemini'nin yaptığı gibi) e-ticaret formatına çevirir (27.10.2026).

Kurulum: ~/.claude/skills/flux-kontext/ComfyUI (+ custom_nodes/ComfyUI-GGUF), ekran kartı RTX 4050 6 GB.
Modeller: flux1-kontext-dev-Q4_K_S.gguf, t5-v1_1-xxl-encoder-Q4_K_M.gguf, clip_l.safetensors, ae.safetensors.

    python analiz/84_kontext_isle.py <is.json> <cikti klasoru> [--adim 20] [--tohum 7]
is.json: [{"ad": "...", "kaynak": "dosya", "istem": "(isteğe bağlı, ürüne özel ek İngilizce cümle)"}]
ComfyUI sunucusu (127.0.0.1:8188) çalışmıyorsa açılır, işler sırayla tek tek yapılır, sonunda kapatılır.
Ekran kartı koruması: her işten önce GPU 78°C üstündeyse 65°C'ye inene kadar beklenir; 30 işte bir 15 dk mola.
Çıktısı olan işler atlanır (yarıda kesilirse aynı komutla kaldığı yerden sürer). Ürün başı ~3 dk (6 GB VRAM, 20 adım).
Çıktı ham Kontext görselidir; beyaz zemin / kırpma / teslim için 83_gemini_isle.py ile aynı adımlar uygulanır.
"""
import sys, os, io, json, time, shutil, subprocess, urllib.request, urllib.parse, uuid

CUI = os.path.expanduser('~/.claude/skills/flux-kontext/ComfyUI')
URL = 'http://127.0.0.1:8188'
TEMEL = ('Remove everything except the product itself: no box, no packaging carton, no hands, no face, no text overlays, '
         'no badges, no stickers, no decorations, no cream smears, no props, no frame. Show only the product, complete and '
         'not cropped, centered, front view, on a pure white background with no hard shadow. Keep the product shape, cap, '
         'proportions and colors identical, and keep every word of the printed label exactly as in the original image, '
         'letter by letter, same order, same font; do not add, remove or rewrite any text.')


def iste(yol, veri=None):
    r = urllib.request.Request(URL + yol, data=json.dumps(veri).encode() if veri is not None else None,
                               headers={'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(r, timeout=30).read())


def ayakta():
    try:
        iste('/system_stats'); return True
    except Exception:
        return False


def sicaklik():
    try:
        return int(subprocess.run(['nvidia-smi', '--query-gpu=temperature.gpu', '--format=csv,noheader'],
                                  capture_output=True, text=True, timeout=10).stdout.strip())
    except Exception:
        return 0


def sogut(ust=78, alt=65):
    """Dizüstü ekran kartını korur: üst eşiği aşınca alt eşiğe inene kadar bekler."""
    s = sicaklik()
    if s >= ust:
        t = time.time()
        while sicaklik() > alt and time.time() - t < 900:
            time.sleep(15)
        print('  soğuma: %d°C -> %d°C, %.0fs' % (s, sicaklik(), time.time() - t), flush=True)


def akis(resim, istem, adim, tohum):
    return {
        '1': {'class_type': 'UnetLoaderGGUF', 'inputs': {'unet_name': 'flux1-kontext-dev-Q4_K_S.gguf'}},
        '2': {'class_type': 'DualCLIPLoaderGGUF', 'inputs': {'clip_name1': 'clip_l.safetensors',
              'clip_name2': 't5-v1_1-xxl-encoder-Q4_K_M.gguf', 'type': 'flux'}},
        '3': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'ae.safetensors'}},
        '4': {'class_type': 'LoadImage', 'inputs': {'image': resim}},
        '5': {'class_type': 'FluxKontextImageScale', 'inputs': {'image': ['4', 0]}},
        '6': {'class_type': 'VAEEncode', 'inputs': {'pixels': ['5', 0], 'vae': ['3', 0]}},
        '7': {'class_type': 'CLIPTextEncode', 'inputs': {'text': istem, 'clip': ['2', 0]}},
        '8': {'class_type': 'ReferenceLatent', 'inputs': {'conditioning': ['7', 0], 'latent': ['6', 0]}},
        '9': {'class_type': 'FluxGuidance', 'inputs': {'conditioning': ['8', 0], 'guidance': 2.5}},
        '10': {'class_type': 'ConditioningZeroOut', 'inputs': {'conditioning': ['7', 0]}},
        '11': {'class_type': 'KSampler', 'inputs': {'model': ['1', 0], 'positive': ['9', 0], 'negative': ['10', 0],
               'latent_image': ['6', 0], 'seed': tohum, 'steps': adim, 'cfg': 1.0, 'sampler_name': 'euler',
               'scheduler': 'simple', 'denoise': 1.0}},
        '12': {'class_type': 'VAEDecode', 'inputs': {'samples': ['11', 0], 'vae': ['3', 0]}},
        '13': {'class_type': 'SaveImage', 'inputs': {'images': ['12', 0], 'filename_prefix': 'kontext'}},
    }


def main():
    isler = json.load(open(sys.argv[1], encoding='utf-8'))
    cik = sys.argv[2]; os.makedirs(cik, exist_ok=True)
    adim = int(sys.argv[sys.argv.index('--adim') + 1]) if '--adim' in sys.argv else 20
    tohum = int(sys.argv[sys.argv.index('--tohum') + 1]) if '--tohum' in sys.argv else 7
    sunucu = None
    if not ayakta():
        log = open(os.path.join(cik, '_comfyui.log'), 'w', encoding='utf-8')
        sunucu = subprocess.Popen([sys.executable, 'main.py', '--listen', '127.0.0.1', '--port', '8188',
                                   '--disable-auto-launch'], cwd=CUI, stdout=log, stderr=subprocess.STDOUT)
        for _ in range(180):
            if ayakta(): break
            time.sleep(2)
        else:
            sys.exit('ComfyUI açılmadı, günlük: ' + log.name)
    try:
        for n, i in enumerate(isler):
            if os.path.exists(os.path.join(cik, i['ad'] + '.png')):
                continue                                # yarıda kalan işe kaldığı yerden devam
            if n and n % 30 == 0:                       # 30 üründe bir 15 dk mola
                print('  mola 15 dk', flush=True); time.sleep(900)
            sogut()
            t = time.time()
            ad = 'gg_' + i['ad'] + os.path.splitext(i['kaynak'])[1]
            shutil.copyfile(i['kaynak'], os.path.join(CUI, 'input', ad))
            istem = (i.get('istem', '') + ' ' + TEMEL).strip()
            pid = iste('/prompt', {'prompt': akis(ad, istem, adim, tohum), 'client_id': str(uuid.uuid4())})['prompt_id']
            while True:
                h = iste('/history/' + pid)
                if pid in h and h[pid].get('status', {}).get('completed') is not None:
                    break
                time.sleep(2)
            st = h[pid]['status']
            if st.get('status_str') != 'success':
                print(i['ad'], 'HATA', json.dumps(st.get('messages', ''))[-400:], flush=True); continue
            img = h[pid]['outputs']['13']['images'][0]
            q = urllib.parse.urlencode({'filename': img['filename'], 'subfolder': img['subfolder'], 'type': img['type']})
            veri = urllib.request.urlopen(URL + '/view?' + q, timeout=60).read()
            open(os.path.join(cik, i['ad'] + '.png'), 'wb').write(veri)
            os.remove(os.path.join(CUI, 'output', img['subfolder'], img['filename']))   # ComfyUI kopyası birikmesin
            os.remove(os.path.join(CUI, 'input', ad))
            print(i['ad'], 'tamam', '%.0fs' % (time.time() - t), flush=True)
    finally:
        if sunucu:
            sunucu.terminate()


if __name__ == '__main__':
    main()
