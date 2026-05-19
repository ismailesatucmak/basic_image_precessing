#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import io, base64, numpy as np, cv2
from flask import Flask, request, jsonify, render_template
import algoritmalar as alg

app = Flask(__name__)

# Bellekte görüntü deposu: {1: np_array, 2: np_array, 'original': np_array, 'last_result': np_array}
images = {}

OPERATIONS = [
    {"key": "gri",       "label": "1 · Gri Dönüşüm",              "requires_img2": False,
     "params": []},
    {"key": "binary",    "label": "2 · Binary Dönüşüm",           "requires_img2": False,
     "params": [{"name": "esik", "type": "slider", "min": 0, "max": 255, "default": 127, "step": 1}]},
    {"key": "dondurme",  "label": "3 · Görüntü Döndürme",         "requires_img2": False,
     "params": [{"name": "aci", "type": "slider", "min": -180, "max": 180, "default": 45, "step": 1}]},
    {"key": "kirpma",    "label": "4 · Görüntü Kırpma",           "requires_img2": False,
     "params": [
         {"name": "x1", "type": "number", "min": 0, "max": 9999, "default": 50},
         {"name": "y1", "type": "number", "min": 0, "max": 9999, "default": 50},
         {"name": "x2", "type": "number", "min": 1, "max": 9999, "default": 200},
         {"name": "y2", "type": "number", "min": 1, "max": 9999, "default": 200},
     ]},
    {"key": "olcekle",   "label": "5 · Yaklaştırma/Uzaklaştırma", "requires_img2": False,
     "params": [
         {"name": "olcek_x", "type": "slider", "min": 0.1, "max": 4.0, "default": 1.5, "step": 0.1},
         {"name": "olcek_y", "type": "slider", "min": 0.1, "max": 4.0, "default": 1.5, "step": 0.1},
     ]},
    {"key": "rgb2hsv",   "label": "6 · Renk Uzayı (RGB→HSV)",    "requires_img2": False,
     "params": []},
    {"key": "hsv_ayar",  "label": "6b · HSV Kanal Ayarı",         "requires_img2": False,
     "params": [
         {"name": "h_ofset",  "type": "slider", "min": -180, "max": 180, "default": 0,   "step": 1},
         {"name": "s_faktor", "type": "slider", "min": 0.0,  "max": 2.0, "default": 1.0, "step": 0.05},
         {"name": "v_faktor", "type": "slider", "min": 0.0,  "max": 2.0, "default": 1.0, "step": 0.05},
     ]},
    {"key": "hsv2rgb",   "label": "7 · Renk Uzayı (HSV→RGB)",    "requires_img2": False,
     "params": []},
    {"key": "rgb_ayar",  "label": "7b · RGB Kanal Ayarı",         "requires_img2": False,
     "params": [
         {"name": "r_faktor", "type": "slider", "min": 0.0, "max": 2.0, "default": 1.0, "step": 0.05},
         {"name": "g_faktor", "type": "slider", "min": 0.0, "max": 2.0, "default": 1.0, "step": 0.05},
         {"name": "b_faktor", "type": "slider", "min": 0.0, "max": 2.0, "default": 1.0, "step": 0.05},
     ]},
    {"key": "prism",     "label": "8 · Prism Renk Uzayı",          "requires_img2": False,
     "params": [{"name": "karisim", "type": "slider", "min": 0.0, "max": 1.0, "default": 1.0, "step": 0.05}]},
    {"key": "lines",     "label": "9 · Lines Renk Uzayı",          "requires_img2": False,
     "params": [{"name": "band", "type": "slider", "min": 2, "max": 16, "default": 8, "step": 1}]},
    {"key": "histogram", "label": "10 · Histogram + Germe",       "requires_img2": False,
     "params": []},
    {"key": "cikarma",   "label": "11 · Görüntü Çıkarma",         "requires_img2": True,
     "params": []},
    {"key": "carpma",    "label": "12 · Görüntü Çarpma",          "requires_img2": True,
     "params": []},
    {"key": "kontrast",  "label": "13 · Kontrast Ayarı",          "requires_img2": False,
     "params": [{"name": "faktor", "type": "slider", "min": 0.0, "max": 2.0, "default": 0.5, "step": 0.05}]},
    {"key": "median",    "label": "14 · Konvolüsyon Medyan Filtresi",         "requires_img2": False,
     "params": [{"name": "kernel", "type": "select", "options": ["3","5","7","9"], "default": "3"}]},
    {"key": "cift_esik", "label": "15 · Çift Eşikleme",           "requires_img2": False,
     "params": [
         {"name": "dusuk",  "type": "slider", "min": 0, "max": 254, "default": 80,  "step": 1},
         {"name": "yuksek", "type": "slider", "min": 1, "max": 255, "default": 180, "step": 1},
     ]},
    {"key": "canny",     "label": "16 · Canny Kenar Bulma",       "requires_img2": False,
     "params": [
         {"name": "dusuk",  "type": "slider", "min": 1,   "max": 200, "default": 50,  "step": 1},
         {"name": "yuksek", "type": "slider", "min": 1,   "max": 400, "default": 150, "step": 1},
         {"name": "sigma",  "type": "slider", "min": 0.5, "max": 3.0, "default": 1.4, "step": 0.1},
     ]},
    {"key": "gurultu",   "label": "17 · Salt&Pepper + Filtre",    "requires_img2": False,
     "params": [
         {"name": "yogunluk", "type": "slider", "min": 0.01, "max": 0.30, "default": 0.05, "step": 0.01},
         {"name": "filtre",   "type": "select", "options": ["median","mean","sadece gurultu"], "default": "median"},
         {"name": "kernel",   "type": "select", "options": ["3","5","7"], "default": "3"},
     ]},
    {"key": "motion",    "label": "18 · Motion Blur",             "requires_img2": False,
     "params": [
         {"name": "boyut", "type": "slider", "min": 3,   "max": 30,  "default": 15, "step": 1},
         {"name": "aci",   "type": "slider", "min": 0,   "max": 180, "default": 0,  "step": 1},
     ]},
    {"key": "morfoloji", "label": "19 · Morfolojik İşlem",        "requires_img2": False,
     "params": [
         {"name": "islem",  "type": "select", "options": ["dilate","erode","opening","closing"], "default": "dilate"},
         {"name": "kernel", "type": "select", "options": ["3","5","7","9"], "default": "3"},
     ]},
]


def img_to_b64(img_bgr):
    """BGR numpy array → base64 PNG string."""
    _, buf = cv2.imencode('.png', img_bgr)
    return 'data:image/png;base64,' + base64.b64encode(buf).decode()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/operations')
def api_operations():
    return jsonify(OPERATIONS)


@app.route('/api/upload', methods=['POST'])
def api_upload():
    slot = int(request.form.get('slot', 1))
    file = request.files.get('file')
    if not file:
        return jsonify({'ok': False, 'error': 'Dosya bulunamadı'}), 400

    buf = np.frombuffer(file.read(), np.uint8)
    img = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    if img is None:
        return jsonify({'ok': False, 'error': 'Geçersiz görüntü dosyası'}), 400

    img = alg.goruntu_kucult(img, maks_boyut=600)
    images[slot] = img
    if slot == 1:
        images['original'] = img.copy()
        images.pop('last_result', None)
    return jsonify({'ok': True, 'preview': img_to_b64(img),
                    'width': img.shape[1], 'height': img.shape[0]})


@app.route('/api/process', methods=['POST'])
def api_process():
    data = request.get_json()
    op = data.get('operation')
    p = data.get('params', {})

    img = images.get(1)
    if img is None:
        return jsonify({'ok': False, 'error': 'Görüntü 1 yüklenmedi'}), 400

    try:
        result = _dispatch(op, p, img)
    except ValueError as e:
        return jsonify({'ok': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'ok': False, 'error': f'İşlem hatası: {e}'}), 500

    if isinstance(result, dict):
        return jsonify({'ok': True, **result})

    images['last_result'] = result
    return jsonify({'ok': True, 'result': img_to_b64(result)})


def _dispatch(op, p, img):
    if op == 'gri':
        return alg.gri_donusum(img)

    elif op == 'binary':
        return alg.binary_donusum(img, int(p.get('esik', 127)))

    elif op == 'dondurme':
        return alg.goruntu_dondurme(img, float(p.get('aci', 45)))

    elif op == 'kirpma':
        return alg.goruntu_kirpma(img,
            int(p.get('x1', 0)), int(p.get('y1', 0)),
            int(p.get('x2', 200)), int(p.get('y2', 200)))

    elif op == 'olcekle':
        return alg.goruntu_olcekle(img,
            float(p.get('olcek_x', 1.5)), float(p.get('olcek_y', 1.5)))

    elif op == 'rgb2hsv':
        return alg.rgb_to_hsv_manuel(img)

    elif op == 'hsv2rgb':
        return alg.hsv_to_bgr_manuel(img)

    elif op == 'hsv_ayar':
        return alg.hsv_kanal_ayarla(img,
            float(p.get('h_ofset', 0)),
            float(p.get('s_faktor', 1.0)),
            float(p.get('v_faktor', 1.0)))

    elif op == 'rgb_ayar':
        return alg.rgb_kanal_ayarla(img,
            float(p.get('r_faktor', 1.0)),
            float(p.get('g_faktor', 1.0)),
            float(p.get('b_faktor', 1.0)))

    elif op == 'prism':
        return alg.prism_filtre(img, float(p.get('karisim', 1.0)))

    elif op == 'lines':
        return alg.lines_filtre(img, int(p.get('band', 8)))

    elif op == 'histogram':
        return _histogram_isle(img)

    elif op == 'cikarma':
        img2 = images.get(2)
        if img2 is None:
            raise ValueError('Görüntü 2 yüklenmedi')
        return alg.goruntu_cikarma(img, img2)

    elif op == 'carpma':
        img2 = images.get(2)
        if img2 is None:
            raise ValueError('Görüntü 2 yüklenmedi')
        return alg.goruntu_carpma(img, img2)

    elif op == 'kontrast':
        return alg.kontrast_ayarla(img, float(p.get('faktor', 0.5)))

    elif op == 'median':
        gray = alg.gri_donusum(img)
        return alg.median_filtre(gray, int(p.get('kernel', 3)))

    elif op == 'cift_esik':
        d = int(p.get('dusuk', 80))
        y = int(p.get('yuksek', 180))
        if d >= y:
            raise ValueError('Düşük eşik, yüksek eşikten küçük olmalı')
        gray = alg.gri_donusum(img)
        return alg.cift_esikleme(gray, d, y)

    elif op == 'canny':
        gray = alg.gri_donusum(img)
        return alg.canny_kenar_bulma(gray,
            float(p.get('dusuk', 50)), float(p.get('yuksek', 150)),
            float(p.get('sigma', 1.4)))

    elif op == 'gurultu':
        gray = alg.gri_donusum(img)
        gurultulu = alg.salt_pepper_gurultu(gray, float(p.get('yogunluk', 0.05)))
        filtre_sec = p.get('filtre', 'median')
        k = int(p.get('kernel', 3))
        if filtre_sec == 'median':
            filtrelenmis = alg.median_filtre(gurultulu, k)
        elif filtre_sec == 'mean':
            filtrelenmis = alg.ortalama_filtre(gurultulu, k)
        else:
            filtrelenmis = gurultulu
        return {'noisy': img_to_b64(gurultulu), 'result': img_to_b64(filtrelenmis)}

    elif op == 'motion':
        return alg.motion_blur(img, int(p.get('boyut', 15)), float(p.get('aci', 0)))

    elif op == 'morfoloji':
        binary = alg.binary_donusum(img)
        return alg.morfoloji_isle(binary, p.get('islem', 'dilate'), int(p.get('kernel', 3)))

    else:
        raise ValueError(f'Bilinmeyen işlem: {op}')


def _histogram_isle(img):
    """Histogram: orijinal + gerilmiş görüntü + iki histogram grafiği döner."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    gray = alg.gri_donusum(img)
    gerilmis = alg.histogram_germe(gray)
    hist_once = alg.histogram_hesapla(gray)
    hist_sonra = alg.histogram_hesapla(gerilmis)

    orig_min, orig_max = int(gray.min()), int(gray.max())
    ger_min, ger_max = int(gerilmis.min()), int(gerilmis.max())

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 2.5), facecolor='#1e1e2e')
    x = np.arange(256)

    for ax, hist, color, fill, title in [
        (ax1, hist_once,  '#38bdf8', '#0ea5e9',
         f'Orijinal Histogram  (aralık: {orig_max - orig_min})'),
        (ax2, hist_sonra, '#34d399', '#10b981',
         f'Gerilmiş Histogram  [min={ger_min}  max={ger_max}]'),
    ]:
        ax.plot(x, hist, color=color, linewidth=1)
        ax.fill_between(x, hist, alpha=0.4, color=fill)
        ax.set_facecolor('#1e1e2e')
        ax.tick_params(colors='#94a3b8', labelsize=7)
        ax.set_title(title, color='#e2e8f0', fontsize=8)
        ax.set_xlim(0, 255)

    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format='png', facecolor='#1e1e2e')
    plt.close(fig)
    buf.seek(0)
    hist_b64 = 'data:image/png;base64,' + base64.b64encode(buf.read()).decode()

    return {
        'result': img_to_b64(gerilmis),
        'original': img_to_b64(img),
        'histogram': hist_b64,
        'orig_min': orig_min, 'orig_max': orig_max,
        'ger_min': ger_min, 'ger_max': ger_max,
    }


@app.route('/api/use_result', methods=['POST'])
def api_use_result():
    last = images.get('last_result')
    if last is None:
        return jsonify({'ok': False, 'error': 'Henüz işlenmiş görüntü yok'}), 400
    images[1] = last.copy()
    return jsonify({'ok': True, 'preview': img_to_b64(images[1]),
                    'width': images[1].shape[1], 'height': images[1].shape[0]})


@app.route('/api/reset', methods=['POST'])
def api_reset():
    original = images.get('original')
    if original is None:
        return jsonify({'ok': False, 'error': 'Orijinal görüntü bulunamadı'}), 400
    images[1] = original.copy()
    images.pop('last_result', None)
    return jsonify({'ok': True, 'preview': img_to_b64(images[1]),
                    'width': images[1].shape[1], 'height': images[1].shape[0]})


if __name__ == '__main__':
    app.run(debug=True, port=5000)
