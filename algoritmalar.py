#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════╗
║  GÖRÜNTÜ İŞLEME ALGORİTMALARI                                    ║
║  Tüm algoritmalar piksel/matris seviyesinde sıfırdan             ║
║  numpy dizileri, döngüler ve matematiksel formüller ile          ║
║  kodlanmıştır. Yasak hiçbir fonksiyon kullanılmamıştır.          ║
╚══════════════════════════════════════════════════════════════════╝

"""

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


# ══════════════════════════════════════════════════════════════════
# YARDIMCI FONKSİYON
# ══════════════════════════════════════════════════════════════════

def goruntu_kucult(img, maks_boyut=450):
    """
    İşlem süresi makul kalsın diye görüntüyü en fazla 'maks_boyut'
    piksele küçültür. Oran korunur.

    Küçültme: En Yakın Komşu interpolasyonu (döngüsüz numpy indeksleme).
    maks_boyut artırılırsa işlemler yavaşlar; azaltılırsa hız artar.
    """
    h, w = img.shape[:2]
    if max(h, w) <= maks_boyut:
        return img.copy()
    # En büyük kenara göre ölçek hesapla
    olcek = maks_boyut / max(h, w)
    return goruntu_olcekle(img, olcek, olcek)


# ══════════════════════════════════════════════════════════════════
# 1. GRİ DÖNÜŞÜM
# ══════════════════════════════════════════════════════════════════

def gri_donusum(img):
    """
    Renkli BGR görüntüyü gri tonlamalıya dönüştürür.

    """
    if len(img.shape) == 2:
        return img.copy()  # Görüntü zaten gri, doğrudan döndür

    B = img[:, :, 0].astype(np.float64)   # Mavi kanal
    G = img[:, :, 1].astype(np.float64)   # Yeşil kanal
    R = img[:, :, 2].astype(np.float64)   # Kırmızı kanal

    # Ağırlıklı toplam: Her pikselin gri değerini hesapla
    gray = 0.299 * R + 0.587 * G + 0.114 * B

    return gray.astype(np.uint8)  # 0-255 tamsayıya dönüştür


# ══════════════════════════════════════════════════════════════════
# 2. BINARY DÖNÜŞÜM
# ══════════════════════════════════════════════════════════════════

def binary_donusum(img, esik=127):
    """
    Görüntüyü ikili (siyah/beyaz) görüntüye dönüştürür.

    """
    gray = gri_donusum(img)   # Önce gri tonlamaya çevir

    # np.where: koşul True → 255, False → 0 atar (piksel piksel)
    binary = np.where(gray > esik, 255, 0)

    return binary.astype(np.uint8)


# ══════════════════════════════════════════════════════════════════
# 3. GÖRÜNTÜ DÖNDÜRME
# ══════════════════════════════════════════════════════════════════

def goruntu_dondurme(img, aci_derece):
    """
    Görüntüyü merkez etrafında döndürür — TERS HARİTALAMA ile.

    """
    aci_rad = np.radians(aci_derece)   # Dereceyi radyana çevir
    h, w = img.shape[:2]
    cx, cy = w / 2.0, h / 2.0          # Orijinal merkez

    # Döndürme sonrası yeni çerçeve boyutunu hesapla
    cos_abs = abs(np.cos(aci_rad))
    sin_abs = abs(np.sin(aci_rad))
    yeni_w = int(np.ceil(w * cos_abs + h * sin_abs))
    yeni_h = int(np.ceil(h * cos_abs + w * sin_abs))
    ncx, ncy = yeni_w / 2.0, yeni_h / 2.0  # Yeni merkez

    # Tüm hedef koordinatlar için ızgara oluştur (vektörize)
    xs = np.arange(yeni_w) - ncx   # x koordinatları merkeze göre
    ys = np.arange(yeni_h) - ncy   # y koordinatları merkeze göre
    x_grid, y_grid = np.meshgrid(xs, ys)  # 2D koordinat ızgarası

    # Ters döndürme: -aci_rad açısı kullan
    cos_inv = np.cos(-aci_rad)
    sin_inv = np.sin(-aci_rad)

    # Her hedef pikseli için kaynak koordinatını hesapla
    src_x = (cos_inv * x_grid - sin_inv * y_grid + cx).astype(int)
    src_y = (sin_inv * x_grid + cos_inv * y_grid + cy).astype(int)

    # Kaynak koordinatı görüntü sınırları içinde mi? (Boolean maske)
    gecerli = (src_x >= 0) & (src_x < w) & (src_y >= 0) & (src_y < h)

    if len(img.shape) == 3:
        sonuc = np.zeros((yeni_h, yeni_w, img.shape[2]), dtype=np.uint8)
        sonuc[gecerli] = img[src_y[gecerli], src_x[gecerli]]  # Geçerli pikselleri kopyala
    else:
        sonuc = np.zeros((yeni_h, yeni_w), dtype=np.uint8)
        sonuc[gecerli] = img[src_y[gecerli], src_x[gecerli]]

    return sonuc


# ══════════════════════════════════════════════════════════════════
# 4. GÖRÜNTÜ KIRPMA
# ══════════════════════════════════════════════════════════════════

def goruntu_kirpma(img, x1, y1, x2, y2):
    """
    Görüntüden (x1,y1)–(x2,y2) dikdörtgenini keser.

    """
    h, w = img.shape[:2]

    # Koordinatları görüntü sınırlarıyla kısıtla (sınır dışı hata vermez)
    x1 = max(0, min(int(x1), w - 1))
    y1 = max(0, min(int(y1), h - 1))
    x2 = max(x1 + 1, min(int(x2), w))   # En az 1 piksel genişlik
    y2 = max(y1 + 1, min(int(y2), h))

    return img[y1:y2, x1:x2].copy()  # Bellek bağımsız kopya döndür


# ══════════════════════════════════════════════════════════════════
# 5. GÖRÜNTÜ YAKLAŞTIRMA / UZAKLAŞTIRMA
# ══════════════════════════════════════════════════════════════════

def goruntu_olcekle(img, olcek_x, olcek_y):
    """
    Görüntüyü merkezden En Yakın Komşu interpolasyonuyla yaklaştırır/uzaklaştırır.
    Çıktı boyutu her zaman orijinalle aynıdır; görüntü merkezi sabit kalır.

    olcek > 1 → yaklaştırma (merkez bölge büyütülür, kenarlar kırpılır)
    olcek < 1 → uzaklaştırma (görüntü küçülür, kenarlar siyahla doldurulur)
    """
    h, w = img.shape[:2]
    kanallar = img.shape[2] if img.ndim == 3 else 1

    # Hedef piksel (r, c) → kaynak piksel: merkez etrafında ters dönüşüm
    # src = merkez + (dst - merkez) / olcek
    merkez_y, merkez_x = h / 2.0, w / 2.0

    dst_y = np.arange(h)
    dst_x = np.arange(w)

    src_y = np.floor((dst_y - merkez_y) / olcek_y + merkez_y).astype(int)
    src_x = np.floor((dst_x - merkez_x) / olcek_x + merkez_x).astype(int)

    # Sınır dışı koordinatları işaretle (siyah dolgu için)
    gecerli_y = (src_y >= 0) & (src_y < h)
    gecerli_x = (src_x >= 0) & (src_x < w)

    # Sınır dışına çıkanları geçici olarak 0'a sabitle (indeks hatası olmasın)
    src_y_clip = np.clip(src_y, 0, h - 1)
    src_x_clip = np.clip(src_x, 0, w - 1)

    # Tam görüntüyü örnekle
    if img.ndim == 3:
        sonuc = img[np.ix_(src_y_clip, src_x_clip)]
    else:
        sonuc = img[np.ix_(src_y_clip, src_x_clip)]

    sonuc = sonuc.copy()

    # Sınır dışı satır/sütunları siyah yap
    sinir_disi_satir = ~gecerli_y
    sinir_disi_sutun = ~gecerli_x
    sonuc[sinir_disi_satir, :] = 0
    sonuc[:, sinir_disi_sutun] = 0

    return sonuc


# ══════════════════════════════════════════════════════════════════
# 6. RENK UZAYI DÖNÜŞÜMLERİ
# ══════════════════════════════════════════════════════════════════

def rgb_to_hsv_manuel(img_bgr):
    """
    BGR görüntüyü HSV renk uzayına dönüştürür.

    """
    # BGR → 0–1 aralığına normalize et
    r = img_bgr[:, :, 2].astype(np.float64) / 255.0
    g = img_bgr[:, :, 1].astype(np.float64) / 255.0
    b = img_bgr[:, :, 0].astype(np.float64) / 255.0

    cmax = np.maximum(np.maximum(r, g), b)    # Her pikselde max kanal
    cmin = np.minimum(np.minimum(r, g), b)    # Her pikselde min kanal
    delta = cmax - cmin                        # Renk aralığı

    # ── Ton (Hue) ──────────────────────────────────────────────
    h = np.zeros_like(r)
    eps = 1e-10  # Sıfıra bölmeyi önle

    mr = (cmax == r) & (delta > eps)   # En büyük kanal Kırmızı ise
    mg = (cmax == g) & (delta > eps)   # En büyük kanal Yeşil ise
    mb = (cmax == b) & (delta > eps)   # En büyük kanal Mavi ise

    h[mr] = 60.0 * (((g[mr] - b[mr]) / delta[mr]) % 6)
    h[mg] = 60.0 * ((b[mg] - r[mg]) / delta[mg] + 2.0)
    h[mb] = 60.0 * ((r[mb] - g[mb]) / delta[mb] + 4.0)

    # ── Doygunluk (Saturation) ─────────────────────────────────
    # np.where her iki dalı da hesaplar; cmax=0 olan piksellerde delta/cmax
    # sıfıra bölme yaratır. safe_cmax: sıfır olan yerlere 1 koy → bölme güvenli,
    # np.where zaten o sonucu atar (s=0 seçilir).
    safe_cmax = np.where(cmax < eps, 1.0, cmax)
    s = np.where(cmax < eps, 0.0, delta / safe_cmax)

    # ── OpenCV ölçeğine çevir: H→H/2, S/V→×255 ────────────────
    hsv = np.stack([h / 2.0, s * 255.0, cmax * 255.0], axis=2)
    return np.clip(hsv, 0, 255).astype(np.uint8)


def hsv_to_bgr_manuel(hsv_img):
    """
    HSV görüntüyü BGR renk uzayına geri dönüştürür.

    """
    h_in = hsv_img[:, :, 0].astype(np.float64) * 2.0    # 0–360
    s_in = hsv_img[:, :, 1].astype(np.float64) / 255.0   # 0–1
    v_in = hsv_img[:, :, 2].astype(np.float64) / 255.0   # 0–1

    c = v_in * s_in                              # Renk yoğunluğu
    h6 = h_in / 60.0                             # 0–6 sektör indeksi
    x = c * (1.0 - np.abs(h6 % 2.0 - 1.0))     # Ara renk bileşeni
    m = v_in - c                                 # Parlaklık ofseti

    r = np.zeros_like(h_in)
    g = np.zeros_like(h_in)
    b = np.zeros_like(h_in)

    # Her sektör için R,G,B atama
    s0 = (h6 >= 0) & (h6 < 1);  r[s0]=c[s0]; g[s0]=x[s0]; b[s0]=0
    s1 = (h6 >= 1) & (h6 < 2);  r[s1]=x[s1]; g[s1]=c[s1]; b[s1]=0
    s2 = (h6 >= 2) & (h6 < 3);  r[s2]=0;     g[s2]=c[s2]; b[s2]=x[s2]
    s3 = (h6 >= 3) & (h6 < 4);  r[s3]=0;     g[s3]=x[s3]; b[s3]=c[s3]
    s4 = (h6 >= 4) & (h6 < 5);  r[s4]=x[s4]; g[s4]=0;     b[s4]=c[s4]
    s5 = (h6 >= 5) & (h6 <= 6); r[s5]=c[s5]; g[s5]=0;     b[s5]=x[s5]

    # m ekle ve 0–255'e ölçekle, BGR sırasında döndür
    bgr = np.stack([(b + m) * 255, (g + m) * 255, (r + m) * 255], axis=2)
    return np.clip(bgr, 0, 255).astype(np.uint8)


def hsv_kanal_ayarla(img_bgr, h_ofset=0, s_faktor=1.0, v_faktor=1.0):
    """
    HSV kanallarını ayrı ayrı ayarlar.

    h_ofset  : -180 … +180  → Ton kayması (renk tekerleği üzerinde döner)
    s_faktor :  0.0 … 2.0   → Doygunluk çarpanı (0=gri, 1=değişmez, 2=2×)
    v_faktor :  0.0 … 2.0   → Parlaklık çarpanı  (0=siyah, 1=değişmez, 2=2×)
    """
    r = img_bgr[:, :, 2].astype(np.float64) / 255.0
    g = img_bgr[:, :, 1].astype(np.float64) / 255.0
    b = img_bgr[:, :, 0].astype(np.float64) / 255.0

    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin
    eps = 1e-10

    # Hue (0–360)
    h = np.zeros_like(r)
    mr = (cmax == r) & (delta > eps)
    mg = (cmax == g) & (delta > eps)
    mb = (cmax == b) & (delta > eps)
    h[mr] = 60.0 * (((g[mr] - b[mr]) / delta[mr]) % 6)
    h[mg] = 60.0 * ((b[mg] - r[mg]) / delta[mg] + 2.0)
    h[mb] = 60.0 * ((r[mb] - g[mb]) / delta[mb] + 4.0)

    safe_cmax = np.where(cmax < eps, 1.0, cmax)
    s = np.where(cmax < eps, 0.0, delta / safe_cmax)
    v = cmax

    # Kanal ayarlamaları
    h = (h + h_ofset) % 360.0          # Ton: modulo ile sarma
    s = np.clip(s * s_faktor, 0.0, 1.0)
    v = np.clip(v * v_faktor, 0.0, 1.0)

    # HSV → BGR
    h6 = h / 60.0
    c  = v * s
    x  = c * (1.0 - np.abs(h6 % 2.0 - 1.0))
    m  = v - c

    ro = np.zeros_like(h)
    go = np.zeros_like(h)
    bo = np.zeros_like(h)
    s0 = (h6 >= 0) & (h6 < 1);  ro[s0]=c[s0]; go[s0]=x[s0]
    s1 = (h6 >= 1) & (h6 < 2);  ro[s1]=x[s1]; go[s1]=c[s1]
    s2 = (h6 >= 2) & (h6 < 3);               go[s2]=c[s2]; bo[s2]=x[s2]
    s3 = (h6 >= 3) & (h6 < 4);               go[s3]=x[s3]; bo[s3]=c[s3]
    s4 = (h6 >= 4) & (h6 < 5);  ro[s4]=x[s4];              bo[s4]=c[s4]
    s5 = (h6 >= 5) & (h6 <= 6); ro[s5]=c[s5];              bo[s5]=x[s5]

    bgr = np.stack([(bo + m) * 255, (go + m) * 255, (ro + m) * 255], axis=2)
    return np.clip(bgr, 0, 255).astype(np.uint8)


def rgb_kanal_ayarla(img_bgr, r_faktor=1.0, g_faktor=1.0, b_faktor=1.0):
    """
    R, G, B kanallarını ayrı ayrı çarpar.

    r/g/b_faktor : 0.0 … 2.0  (0=kanal tamamen söner, 1=değişmez, 2=2×)
    """
    sonuc = img_bgr.astype(np.float64).copy()
    sonuc[:, :, 2] *= r_faktor   # R
    sonuc[:, :, 1] *= g_faktor   # G
    sonuc[:, :, 0] *= b_faktor   # B
    return np.clip(sonuc, 0, 255).astype(np.uint8)


# ══════════════════════════════════════════════════════════════════
# 7. HİSTOGRAM ve HİSTOGRAM GERME
# ══════════════════════════════════════════════════════════════════

def histogram_hesapla(gray_img):
    """
    Gri görüntünün piksel yoğunluk histogramını hesaplar.

    """
    hist = np.zeros(256, dtype=np.int64)  # 256 yoğunluk seviyesi

    duz = gray_img.flatten()  # 2D → 1D dizi

    # Her 0–255 değeri için görüntüdeki piksel sayısını say
    for deger in range(256):
        hist[deger] = np.sum(duz == deger)  # Bu değere eşit piksel adedi

    return hist


def histogram_germe(gray_img):
    """
    Histogram germesi (Histogram Stretching): Kontrastı artırır.

    """
    p_min = int(gray_img.min())   # Görüntüdeki en düşük piksel değeri
    p_max = int(gray_img.max())   # Görüntüdeki en yüksek piksel değeri

    if p_max == p_min:
        return gray_img.copy()    # Düz renk, germe yapılamaz

    # Her pikseli yeni 0–255 aralığına ölçekle
    gerilmis = (gray_img.astype(np.float64) - p_min) / (p_max - p_min) * 255.0
    return gerilmis.astype(np.uint8)


# ══════════════════════════════════════════════════════════════════
# 8. ARİTMETİK İŞLEMLER
# ══════════════════════════════════════════════════════════════════

def goruntu_cikarma(img1, img2):
    """
    İki görüntü arasında piksel bazlı mutlak çıkarma yapar.

    """
    h = min(img1.shape[0], img2.shape[0])   # Ortak yükseklik
    w = min(img1.shape[1], img2.shape[1])   # Ortak genişlik

    # int'e çevir (uint8'de negatif değer taşar), mutlak fark al
    fark = np.abs(img1[:h, :w].astype(np.int32) - img2[:h, :w].astype(np.int32))
    return np.clip(fark, 0, 255).astype(np.uint8)


def goruntu_carpma(img1, img2):
    """
    İki görüntü arasında piksel bazlı çarpma yapar.

    """
    h = min(img1.shape[0], img2.shape[0])
    w = min(img1.shape[1], img2.shape[1])

    # float'a çevir, çarp (normalizasyon yok)
    sonuc = img1[:h, :w].astype(np.float64) * img2[:h, :w].astype(np.float64)
    return np.clip(sonuc, 0, 255).astype(np.uint8)


# ══════════════════════════════════════════════════════════════════
# 9. KONTRAST AZALTMA / ARTIRMA
# ══════════════════════════════════════════════════════════════════

def kontrast_ayarla(img, faktor=0.5):
    """
    Görüntünün kontrastını artırır veya azaltır.

    """
    pivot = 128.0  # Kontrast değişiminin merkezi

    # Pikselleri pivot etrafında ölçekle
    sonuc = pivot + faktor * (img.astype(np.float64) - pivot)
    return np.clip(sonuc, 0, 255).astype(np.uint8)


# ══════════════════════════════════════════════════════════════════
# 10. KONVOLÜSYON İŞLEMİ
# ══════════════════════════════════════════════════════════════════

def konvolusion_float(gray_img, kernel):
    """
    2D doğrusal konvolüsyon — negatif değerleri korur (float döndürür).

    """
    kh, kw = kernel.shape
    pad_h, pad_w = kh // 2, kw // 2

    # Görüntü kenarlarına dolgu ekle (kenar pikselini kopyalar)
    dolgulu = np.pad(gray_img.astype(np.float64),
                     ((pad_h, pad_h), (pad_w, pad_w)), mode='edge')

    # sliding_window_view: her (y,x) konumu için kh×kw pencere oluşturur
    # Sonuç boyutu: [H, W, kh, kw]
    pencereler = sliding_window_view(dolgulu, (kh, kw))

    # Konvolüsyon = korelasyon değil: kernel 180° döndürülür (flip).
    # Simetrik kernelde (Gaussian, ortalama) fark etmez;
    # asimetrik kernelde (Sobel, motion) yön doğru çıkar.
    kernel_flip = kernel[::-1, ::-1]
    sonuc = np.sum(pencereler * kernel_flip, axis=(2, 3))

    return sonuc  # float64, negatif değerler korunur


def manuel_konvolusion(gray_img, kernel):
    """
    Konvolüsyon + 0–255 aralığına kırpma (uint8 döndürür).
    Görüntü yumuşatma ve filtre uygulamaları için kullanılır.
    """
    sonuc = konvolusion_float(gray_img, kernel)
    return np.clip(sonuc, 0, 255).astype(np.uint8)


def median_filtre(gray_img, kernel_boyut=3):
    """
    Medyan Filtresi: Her pikseli komşuluğunun medyanıyla değiştirir.

    """
    pad = kernel_boyut // 2
    dolgulu = np.pad(gray_img, pad, mode='edge')

    # Her konum için kernel_boyut × kernel_boyut penceresi
    pencereler = sliding_window_view(dolgulu, (kernel_boyut, kernel_boyut))
    # pencereler boyutu: [H, W, kernel_boyut, kernel_boyut]

    h, w = gray_img.shape
    # Pencereyi düzleştir: [H, W, k²] → her piksel için k² komşu
    duz = pencereler.reshape(h, w, -1)

    # Her penceredeki k² pikselin medyanını al
    sonuc = np.median(duz, axis=2)

    return sonuc.astype(np.uint8)


def ortalama_filtre(gray_img, kernel_boyut=3):
    """
    Ortalama (Mean) Filtresi: Her pikseli komşuluğunun ortalamasıyla değiştirir.

    """
    # k×k tüm-birler kerneli oluştur, normalize et (toplam = 1)
    kernel = np.ones((kernel_boyut, kernel_boyut), dtype=np.float64)
    kernel /= (kernel_boyut * kernel_boyut)  # Her eleman = 1/k²
    return manuel_konvolusion(gray_img, kernel)


# ══════════════════════════════════════════════════════════════════
# 11. EŞİKLEME (ÇİFT EŞİKLEME)
# ══════════════════════════════════════════════════════════════════

def cift_esikleme(gray_img, dusuk=80, yuksek=180):
    """
    İki eşik değeri kullanarak görüntüyü üç seviyeye ayırır.

    """
    sonuc = np.zeros_like(gray_img)

    # Orta bölge: dusuk ile yuksek arasındaki pikseller gri olur
    sonuc[(gray_img >= dusuk) & (gray_img <= yuksek)] = 128

    # Üst bölge: yüksek eşiği aşan pikseller beyaz olur
    sonuc[gray_img > yuksek] = 255

    # Alt bölge (gray_img < dusuk): zaten 0 (siyah)

    return sonuc


# ══════════════════════════════════════════════════════════════════
# 12. CANNY KENAR BULMA
# ══════════════════════════════════════════════════════════════════

def _gaussian_kernel_olustur(boyut, sigma):
    """
    2D Gaussian yumuşatma kerneli oluşturur.

    """
    k = boyut // 2
    # -k'dan +k'ya koordinat ızgarası oluştur
    x, y = np.mgrid[-k:k+1, -k:k+1]
    # Gaussian formülü uygula
    kernel = np.exp(-(x**2 + y**2) / (2.0 * sigma**2))
    return kernel / kernel.sum()  # Normalize et (toplam=1)


def _maks_bastirma(G, theta):
    """
    Canny Adım 3 — Maksimum Olmayan Baskılama (Non-Maximum Suppression).

    """
    h, w = G.shape
    sonuc = np.zeros_like(G)
    aci = theta * 180.0 / np.pi   # Radyan → Derece
    aci[aci < 0] += 180           # Tüm değerleri 0–180 aralığına al

    for y in range(1, h - 1):            # Kenarları atla (komşu erişimi için)
        for x in range(1, w - 1):
            a = aci[y, x]                # Bu pikselin gradyan yönü

            # Gradyan yönüne en yakın komşuları seç
            if (0 <= a < 22.5) or (157.5 <= a <= 180):
                # Yatay yön (0°): sol ve sağ komşu
                k1, k2 = G[y, x-1], G[y, x+1]
            elif 22.5 <= a < 67.5:
                # 45° çapraz: sağ-üst ve sol-alt
                k1, k2 = G[y-1, x+1], G[y+1, x-1]
            elif 67.5 <= a < 112.5:
                # Dikey yön (90°): üst ve alt komşu
                k1, k2 = G[y-1, x], G[y+1, x]
            else:
                # 135° çapraz: sol-üst ve sağ-alt
                k1, k2 = G[y-1, x-1], G[y+1, x+1]

            # Bu piksel iki komşusundan büyükse yerel maksimumdur → koru
            if G[y, x] >= k1 and G[y, x] >= k2:
                sonuc[y, x] = G[y, x]
            # Aksi hâlde sıfırla (yerel maksimum değil → kenar değil)

    return sonuc


def _histerezis(img, zayif_deger=75, guclu_deger=255):
    """
    Canny Adım 5 — Histerezis ile Kenar Takibi.

    """
    h, w = img.shape
    sonuc = np.zeros_like(img)
    sonuc[img == guclu_deger] = 255   # Güçlü kenarları direkt kopyala

    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if img[y, x] == zayif_deger:
                # 8-komşulukta (3×3 pencere) güçlü kenar var mı?
                komsu = img[y-1:y+2, x-1:x+2]
                if np.any(komsu == guclu_deger):
                    sonuc[y, x] = 255   # Güçlü komşu var → bu da kenar
                # Güçlü komşu yok → sıfırda kalır (kenar değil)

    return sonuc


def canny_kenar_bulma(gray_img, dusuk_esik=50, yuksek_esik=150, sigma=1.4):
    """
    Canny Kenar Algılama Algoritması (5 Adım).

    """
    # ── Adım 1: Gaussian Yumuşatma ───────────────────────────────
    g_kernel = _gaussian_kernel_olustur(5, sigma)
    yumusatilmis = konvolusion_float(gray_img, g_kernel)

    # ── Adım 2: Sobel Gradyanları ────────────────────────────────
    # Yatay kenar kerneli (x yönünde türev yaklaşımı)
    Kx = np.array([[-1, 0, 1],
                   [-2, 0, 2],
                   [-1, 0, 1]], dtype=np.float64)
    # Dikey kenar kerneli (y yönünde türev yaklaşımı)
    Ky = np.array([[ 1,  2,  1],
                   [ 0,  0,  0],
                   [-1, -2, -1]], dtype=np.float64)

    Ix = konvolusion_float(yumusatilmis, Kx)   # float, negatif değerler var
    Iy = konvolusion_float(yumusatilmis, Ky)

    G = np.sqrt(Ix**2 + Iy**2)        # Gradyan büyüklüğü (kenar gücü)
    theta = np.arctan2(Iy, Ix)        # Gradyan yönü (radyan)

    # ── Adım 3: Maksimum Olmayan Baskılama ───────────────────────
    nms = _maks_bastirma(G, theta)    # Kenarları incelt

    # ── Adım 4: Çift Eşikleme ────────────────────────────────────
    GUCLU = 255
    ZAYIF = 75
    gecici = np.zeros_like(nms)
    gecici[nms >= yuksek_esik] = GUCLU    # Güçlü kenar
    gecici[(nms >= dusuk_esik) & (nms < yuksek_esik)] = ZAYIF  # Zayıf kenar

    # ── Adım 5: Histerezis ───────────────────────────────────────
    kenar = _histerezis(gecici, ZAYIF, GUCLU)

    return kenar.astype(np.uint8)


# ══════════════════════════════════════════════════════════════════
# 13. GÜRÜLTÜ EKLEME (SALT & PEPPER)
# ══════════════════════════════════════════════════════════════════

def salt_pepper_gurultu(img, yogunluk=0.05):
    """
    Görüntüye Salt & Pepper (tuz-biber) gürültüsü ekler.

    Salt  (Tuz)  : Rastgele pikseller 255 yapılır → beyaz noktalar
    Pepper (Biber): Rastgele pikseller 0 yapılır  → siyah noktalar

    """
    sonuc = img.copy()
    h, w = img.shape[:2]

    # Her piksel için rastgele değer üret (0–1 arası)
    rastgele = np.random.random((h, w))

    # Biber: rastgele < yogunluk/2 olan pikselleri siyah yap
    biber_mask = rastgele < yogunluk / 2.0
    # Tuz: rastgele ∈ [yogunluk/2, yogunluk) olan pikselleri beyaz yap
    tuz_mask = (rastgele >= yogunluk / 2.0) & (rastgele < yogunluk)

    if len(img.shape) == 3:
        sonuc[biber_mask] = [0, 0, 0]          # Siyah piksel
        sonuc[tuz_mask]   = [255, 255, 255]    # Beyaz piksel
    else:
        sonuc[biber_mask] = 0
        sonuc[tuz_mask]   = 255

    return sonuc


# ══════════════════════════════════════════════════════════════════
# 14. MOTION BLUR FİLTRESİ
# ══════════════════════════════════════════════════════════════════

def motion_blur(img, boyut=15, aci_derece=0):
    """
    Belirtilen yönde hareket bulanıklığı (Motion Blur) uygular.

    """
    kernel = np.zeros((boyut, boyut), dtype=np.float64)
    merkez = boyut // 2          # Kernel merkezi
    aci_rad = np.radians(aci_derece)

    # Merkez boyunca aci_derece yönünde bir çizgi çiz
    for i in range(boyut):
        offset = i - merkez                    # Merkezden uzaklık
        # Açı yönündeki x ve y koordinatları
        x = int(round(merkez + offset * np.cos(aci_rad)))
        y = int(round(merkez + offset * np.sin(aci_rad)))
        if 0 <= x < boyut and 0 <= y < boyut:
            kernel[y, x] = 1.0               # Çizgi üzerindeki hücreyi 1 yap

    # Normalize et: kernel toplamı 1 olmalı (parlaklık değişmesin)
    toplam = kernel.sum()
    if toplam > 0:
        kernel /= toplam

    # Görüntünün her kanalına filtre uygula
    if len(img.shape) == 3:
        kanallar = []
        for k in range(img.shape[2]):
            filtrelenmis = manuel_konvolusion(img[:, :, k], kernel)
            kanallar.append(filtrelenmis)
        return np.stack(kanallar, axis=2)
    else:
        return manuel_konvolusion(img, kernel)


# ══════════════════════════════════════════════════════════════════
# 15. MORFOLOJİK İŞLEMLER
# ══════════════════════════════════════════════════════════════════

def _morfoloji_dilate(binary_img, kernel_boyut=3):
    """
    Genişleme (Dilation): İkili görüntüde beyaz bölgeleri büyütür.

    """
    pad = kernel_boyut // 2
    dolgulu = np.pad(binary_img, pad, mode='constant', constant_values=0)

    # Her konum için kernel_boyut×kernel_boyut pencere
    pencereler = sliding_window_view(dolgulu, (kernel_boyut, kernel_boyut))

    # Herhangi bir komşu 255 ise → max = 255 → beyaz yap
    sonuc = np.max(pencereler, axis=(2, 3))
    return sonuc.astype(np.uint8)


def _morfoloji_erode(binary_img, kernel_boyut=3):
    """
    Aşınma (Erosion): İkili görüntüde beyaz bölgeleri küçültür.

    """
    pad = kernel_boyut // 2
    dolgulu = np.pad(binary_img, pad, mode='constant', constant_values=0)

    pencereler = sliding_window_view(dolgulu, (kernel_boyut, kernel_boyut))

    # Tüm komşular 255 ise → min = 255 → beyaz kal
    sonuc = np.min(pencereler, axis=(2, 3))
    return sonuc.astype(np.uint8)


def morfoloji_isle(binary_img, islem='dilate', kernel_boyut=3):
    """
    Morfolojik işlemlerin birleşik fonksiyonu.

    dilate  → Genişleme: beyaz bölgeler büyür
    erode   → Aşınma:    beyaz bölgeler küçülür
    opening → Açma:  önce erode, sonra dilate (gürültü gider)
    closing → Kapama: önce dilate, sonra erode (delikleri kapat)

    Açma (Opening) = Erode → Dilate:
      Küçük beyaz nesneleri (gürültü) kaldırır, büyükleri korur.
      İnce bağlantıları keser.

    Kapama (Closing) = Dilate → Erode:
      Nesnelerdeki küçük delikleri kapatır.
      Yakın nesneleri birleştirebilir.

    """
    if islem == 'dilate':
        return _morfoloji_dilate(binary_img, kernel_boyut)
    elif islem == 'erode':
        return _morfoloji_erode(binary_img, kernel_boyut)
    elif islem == 'opening':
        # Önce aşındır (küçük nesneleri sil), sonra genişlet (büyükleri geri getir)
        return _morfoloji_dilate(_morfoloji_erode(binary_img, kernel_boyut), kernel_boyut)
    elif islem == 'closing':
        # Önce genişlet (delikleri kapat), sonra aşındır (sınırı geri al)
        return _morfoloji_erode(_morfoloji_dilate(binary_img, kernel_boyut), kernel_boyut)
    else:
        raise ValueError(f"Bilinmeyen işlem: {islem}")


# ══════════════════════════════════════════════════════════════════
# 16. PRISM RENK FİLTRESİ
# ══════════════════════════════════════════════════════════════════

def prism_filtre(img, karisim=1.0):
    """
    Prism Renk Dönüşümü — Görünür Işık Spektrumu LUT.

    Her pikselin parlaklık değerini (0–255) görünür ışık spektrumunun
    bir rengine eşler. 256 girişli bir LUT (Look-Up Table) ile yapılır.

    Parlaklık → Renk Eşlemesi:
        0   (siyah) → Kırmızı  (H = 0°)
        64           → Sarı     (H = 90°)
        128          → Yeşil    (H = 150°)
        192          → Mavi     (H = 210°)
        255 (beyaz)  → Mor      (H = 300°)

    LUT oluşturma formülü (her giriş i ∈ [0,255]):
        H  = i / 255 × 300°
        S  = 0.95,  V = 0.88
        (R,G,B) = HSV_to_RGB(H, S, V)

    karisim: 0 = orijinal, 1 = tam prism
        piksel_son = karisim × prism + (1−karisim) × orijinal

    ┌─ Karisim Değiştirme Etkisi ──────────────────────────────────┐
    │ karisim = 0.0 → orijinal görüntü                             │
    │ karisim = 0.5 → orijinal ve prism karışımı                   │
    │ karisim = 1.0 → tam spektrum renk dönüşümü                   │
    └──────────────────────────────────────────────────────────────┘
    """
    # Parlaklık hesapla (ITU-R BT.601)
    if len(img.shape) == 3:
        lum = (0.299 * img[:, :, 2].astype(np.float64) +
               0.587 * img[:, :, 1].astype(np.float64) +
               0.114 * img[:, :, 0].astype(np.float64))
    else:
        lum = img.astype(np.float64)

    # 256 girişli BGR LUT oluştur
    lut_b = np.zeros(256, dtype=np.float64)
    lut_g = np.zeros(256, dtype=np.float64)
    lut_r = np.zeros(256, dtype=np.float64)

    for i in range(256):
        h  = i / 255.0 * 300.0   # 0–300°: kırmızı → mor
        s  = 0.95
        v  = 0.88
        h6 = h / 60.0
        c  = v * s
        x  = c * (1.0 - abs(h6 % 2.0 - 1.0))
        m  = v - c
        if   h6 < 1: rv, gv, bv = c, x, 0.0
        elif h6 < 2: rv, gv, bv = x, c, 0.0
        elif h6 < 3: rv, gv, bv = 0.0, c, x
        elif h6 < 4: rv, gv, bv = 0.0, x, c
        elif h6 < 5: rv, gv, bv = x, 0.0, c
        else:        rv, gv, bv = c, 0.0, x
        lut_r[i] = (rv + m) * 255.0
        lut_g[i] = (gv + m) * 255.0
        lut_b[i] = (bv + m) * 255.0

    idx = np.clip(lum, 0, 255).astype(np.uint8)
    prism = np.stack([lut_b[idx], lut_g[idx], lut_r[idx]], axis=2).astype(np.float64)

    # Kaynak görüntüyü renkli yap (gri ise 3 kanala genişlet)
    if len(img.shape) == 2:
        kaynak = np.stack([img, img, img], axis=2).astype(np.float64)
    else:
        kaynak = img.astype(np.float64)

    sonuc = karisim * prism + (1.0 - karisim) * kaynak
    return np.clip(sonuc, 0, 255).astype(np.uint8)


# ══════════════════════════════════════════════════════════════════
# 17. LINES RENK FİLTRESİ
# ══════════════════════════════════════════════════════════════════

def lines_filtre(img, band_sayisi=8):
    """
    Lines Renk Dönüşümü — Renkli Bant (Color Band) LUT Filtresi.

    Parlaklık değerlerini 'band_sayisi' eşit dilime böler; her dilime
    spektrumdan farklı bir doygun renk atar. Sonuç: keskin, düz renkli
    bantlardan (lines) oluşan yanlış-renk (false-color) görüntü.

    Adımlar:
      1. Gri parlaklık L hesapla (0–255)
      2. Bant indeksi: k = floor(L / (256 / N))   k ∈ [0, N−1]
      3. Bant rengi: H = k / N × 360°,  S = 0.90,  V = 0.85
      4. HSV → BGR renk dönüşümü (LUT ile)

    ┌─ Band Sayısı Değiştirme Etkisi ──────────────────────────────┐
    │ band = 3  → 3 ana renk bandı (kaba posterize)                │
    │ band = 8  → dengeli, belirgin çizgili görünüm                │
    │ band = 16 → ince bantlar, termik kamera etkisi               │
    └──────────────────────────────────────────────────────────────┘
    """
    if len(img.shape) == 3:
        lum = (0.299 * img[:, :, 2].astype(np.float64) +
               0.587 * img[:, :, 1].astype(np.float64) +
               0.114 * img[:, :, 0].astype(np.float64))
    else:
        lum = img.astype(np.float64)

    n = max(2, int(band_sayisi))

    # Her bant için BGR renk LUT'u oluştur
    lut_b = np.zeros(n, dtype=np.float64)
    lut_g = np.zeros(n, dtype=np.float64)
    lut_r = np.zeros(n, dtype=np.float64)

    for k in range(n):
        h  = k / n * 360.0
        s  = 0.90
        v  = 0.85
        h6 = h / 60.0
        c  = v * s
        x  = c * (1.0 - abs(h6 % 2.0 - 1.0))
        m  = v - c
        if   h6 < 1: rv, gv, bv = c, x, 0.0
        elif h6 < 2: rv, gv, bv = x, c, 0.0
        elif h6 < 3: rv, gv, bv = 0.0, c, x
        elif h6 < 4: rv, gv, bv = 0.0, x, c
        elif h6 < 5: rv, gv, bv = x, 0.0, c
        else:        rv, gv, bv = c, 0.0, x
        lut_r[k] = (rv + m) * 255.0
        lut_g[k] = (gv + m) * 255.0
        lut_b[k] = (bv + m) * 255.0

    # Her pikselin bant indeksini hesapla
    band_idx = np.clip(
        np.floor(lum / 256.0 * n).astype(int), 0, n - 1
    )

    sonuc = np.stack([lut_b[band_idx], lut_g[band_idx], lut_r[band_idx]], axis=2)
    return np.clip(sonuc, 0, 255).astype(np.uint8)
