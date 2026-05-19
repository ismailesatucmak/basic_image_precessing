# Görüntü İşleme Algoritmaları — Detaylı Anlatım

Bu belgede uygulamadaki tüm algoritmalar; nasıl çalıştıkları, hangi parametrelerin neyi değiştirdiği ve matematiksel temelleriyle birlikte açıklanmıştır.

---

## Genel Mimari

Uygulama iki katmandan oluşur:

- **`algoritmalar.py`** — Tüm görüntü işleme mantığı. Hiçbir hazır kütüphane fonksiyonu (OpenCV filtreleri vb.) kullanılmaz; her şey NumPy dizileri, döngüler ve matematiksel formüllerle sıfırdan kodlanmıştır.
- **`app.py`** — Flask web sunucusu. Kullanıcıdan gelen parametreleri alır, `algoritmalar.py` fonksiyonlarını çağırır ve sonuçları base64 PNG olarak tarayıcıya gönderir.

Görüntüler bellekte `images = {1: np_array, 2: np_array}` sözlüğünde tutulur. Yüklenen her görüntü otomatik olarak en büyük kenarı 600 piksel olacak şekilde küçültülür (işlem süresi için).

---

## Yardımcı: Görüntü Küçültme

**Fonksiyon:** `goruntu_kucult(img, maks_boyut=450)`

Görüntünün en büyük kenarı `maks_boyut` pikseli geçiyorsa oranı koruyarak küçültür. İçsel olarak `goruntu_olcekle` kullanır (En Yakın Komşu interpolasyonu).

| Parametre | Etkisi |
|---|---|
| `maks_boyut` büyütülürse | İşlemler yavaşlar ama kalite artar |
| `maks_boyut` küçültülürse | İşlemler hızlanır ama görüntü daha düşük çözünürlüklü olur |

---

## 1 · Gri Dönüşüm

**Fonksiyon:** `gri_donusum(img)`

**Ne yapar:** Renkli (BGR) görüntüyü tek kanallı gri tonlamalı görüntüye çevirir.

**Formül:**

```
Gray = 0.299 × R + 0.587 × G + 0.114 × B
```

**Neden bu katsayılar?**
İnsan gözü yeşile en duyarlı, maviye en az duyarlıdır. Bu katsayılar (ITU-R BT.601 standardı) insan algısına uygun bir parlaklık hesaplar. Eşit ağırlık (0.333 × R + G + B) kullanılsaydı görüntü yanlış parlaklıkta görünürdü.

**Parametre yok.** Girdi renkli ise dönüştürür; zaten griyse kopyasını döndürür.

---

## 2 · Binary Dönüşüm

**Fonksiyon:** `binary_donusum(img, esik=127)`

**Ne yapar:** Her pikseli ya siyah (0) ya da beyaz (255) yapar.

**Adımlar:**
1. Gri dönüşüm uygula
2. Her piksel için: `piksel > esik` ise → 255, değilse → 0

**Formül:**

```
binary[y, x] = 255  eğer gray[y, x] > esik
binary[y, x] = 0    eğer gray[y, x] ≤ esik
```

| Parametre | Aralık | Etkisi |
|---|---|---|
| `esik` | 0–255 | **Düşük değer (0'a yakın):** Çok az piksel siyah kalır, görüntü büyük ölçüde beyaz olur. **Yüksek değer (255'e yakın):** Çok az piksel beyaz kalır, görüntü büyük ölçüde siyah olur. **127:** Piksellerin yaklaşık yarısı beyaz, yarısı siyah olur. |

---

## 3 · Görüntü Döndürme

**Fonksiyon:** `goruntu_dondurme(img, aci_derece)`

**Ne yapar:** Görüntüyü merkez etrafında istenilen açıda döndürür ve görüntü çerçevesi döndürülmüş içeriği tam sığdıracak şekilde büyür.

**Yöntem: Ters Haritalama (Inverse Mapping)**

Direkt haritalamada (kaynak → hedef) bazı hedef pikseller boş kalabilir. Ters haritalama bunu önler: her **hedef** piksel için "bu piksel kaynakta neredeydi?" sorusu sorulur.

**Adımlar:**
1. Döndürme açısını radyana çevir: `θ = aci_derece × π / 180`
2. Yeni çerçeve boyutunu hesapla:
   ```
   yeni_genislik = w × |cos θ| + h × |sin θ|
   yeni_yukseklik = h × |cos θ| + w × |sin θ|
   ```
3. Her hedef piksel `(xₜ, yₜ)` için kaynak koordinatını bul (−θ ile döndür):
   ```
   xₛ = cos(-θ) × (xₜ − cx_yeni) − sin(-θ) × (yₜ − cy_yeni) + cx_orijinal
   yₛ = sin(-θ) × (xₜ − cx_yeni) + cos(-θ) × (yₜ − cy_yeni) + cy_orijinal
   ```
4. `(xₛ, yₛ)` görüntü sınırları içindeyse o pikseli kopyala, dışındaysa siyah bırak.

| Parametre | Aralık | Etkisi |
|---|---|---|
| `aci` | −180° … +180° | Pozitif: saat yönü tersine döner. Negatif: saat yönünde döner. 90° ve 270°'de çerçeve en/boy değiştirir. |

---

## 4 · Görüntü Kırpma

**Fonksiyon:** `goruntu_kirpma(img, x1, y1, x2, y2)`

**Ne yapar:** Görüntünün `(x1, y1)` sol-üst ve `(x2, y2)` sağ-alt köşeleriyle tanımlanan dikdörtgen bölgesini keser.

**Uygulama:** NumPy dizi dilimleme — `img[y1:y2, x1:x2]`

Koordinatlar görüntü sınırlarının dışına taşarsa otomatik olarak sınırlanır. En az 1×1 piksel boyut garantisi vardır.

| Parametre | Etkisi |
|---|---|
| `x1, y1` | Sol üst köşenin koordinatları (piksel cinsinden) |
| `x2, y2` | Sağ alt köşenin koordinatları. `x2 - x1` = genişlik, `y2 - y1` = yükseklik |

---

## 5 · Yaklaştırma / Uzaklaştırma (Ölçekleme)

**Fonksiyon:** `goruntu_olcekle(img, olcek_x, olcek_y)`

**Ne yapar:** Görüntüyü yatay ve dikey eksenlerde bağımsız olarak yeniden boyutlandırır.

**Yöntem: En Yakın Komşu İnterpolasyonu**

Her hedef piksel için kaynak koordinat:
```
xₛ = floor(xₜ / olcek_x)
yₛ = floor(yₜ / olcek_y)
```
Ondalıklı koordinat yuvarlanmaz, doğrudan en yakın tam sayıya indirgenir. Bu nedenle büyütülmüş görüntüde "pikselleşme" (blok görünümü) oluşabilir.

| Parametre | Aralık | Etkisi |
|---|---|---|
| `olcek_x` | 0.1–4.0 | **1.0'dan büyük:** Yatayda büyütme. **1.0'dan küçük:** Yatayda küçültme. |
| `olcek_y` | 0.1–4.0 | **1.0'dan büyük:** Dikeyde büyütme. **1.0'dan küçük:** Dikeyde küçültme. |
| `olcek_x ≠ olcek_y` | | Görüntü oranı bozulur (uzar/sıkışır). |

---

## 6 · Renk Uzayı: RGB → HSV

**Fonksiyon:** `rgb_to_hsv_manuel(img_bgr)`

**Ne yapar:** Her pikseli BGR (Mavi-Yeşil-Kırmızı) renk uzayından HSV (Ton-Doygunluk-Parlaklık) renk uzayına dönüştürür.

**HSV'nin anlamı:**
- **H (Hue / Ton):** Rengin türü — 0°=Kırmızı, 60°=Sarı, 120°=Yeşil, 180°=Cyan, 240°=Mavi, 300°=Mor
- **S (Saturation / Doygunluk):** Rengin canlılığı — 0=gri, 1=tam doygun
- **V (Value / Parlaklık):** Parlaklık düzeyi — 0=siyah, 1=tam parlak

**Hesaplama adımları:**
1. R, G, B değerlerini 0–1 aralığına normalize et
2. `cmax = max(R, G, B)`, `cmin = min(R, G, B)`, `delta = cmax - cmin`
3. Ton hesabı:
   - Eğer `cmax = R`: `H = 60° × ((G−B)/delta mod 6)`
   - Eğer `cmax = G`: `H = 60° × ((B−R)/delta + 2)`
   - Eğer `cmax = B`: `H = 60° × ((R−G)/delta + 4)`
4. Doygunluk: `S = delta / cmax` (cmax=0 ise S=0)
5. Parlaklık: `V = cmax`

**OpenCV formatına çevrim:** H→H/2 (0–180), S ve V → ×255 (0–255)

**Parametre yok.** Görsel çıktı "renk tekerleği" bilgisini gösterir; renkler değişik görünür çünkü H kanalı 0–180 arasında ve yeniden yorumlanıyor.

---

## 6b · HSV Kanal Ayarı

**Fonksiyon:** `hsv_kanal_ayarla(img_bgr, h_ofset=0, s_faktor=1.0, v_faktor=1.0)`

**Ne yapar:** Görüntüyü HSV uzayına çevirir, üç kanalı bağımsız olarak ayarlar ve geri BGR'ye döndürür.

| Parametre | Aralık | Etkisi |
|---|---|---|
| `h_ofset` | −180 … +180 | **Ton kayması.** Renk tekerleği üzerinde döner. +60: kırmızı → sarıya kayar. +120: kırmızı → yeşile kayar. 360°=tam tur (değişmez). |
| `s_faktor` | 0.0 … 2.0 | **Doygunluk çarpanı.** 0=tüm renkler gri olur. 1=değişmez. 2=renkler iki kat daha canlı (doymuş). |
| `v_faktor` | 0.0 … 2.0 | **Parlaklık çarpanı.** 0=görüntü tamamen siyah. 1=değişmez. 2=görüntü iki kat daha parlak (beyaza kayar). |

---

## 7 · Renk Uzayı: HSV → RGB

**Fonksiyon:** `hsv_to_bgr_manuel(hsv_img)`

**Ne yapar:** HSV görüntüyü (örneğin 6. işlemden çıkan) BGR renk uzayına geri dönüştürür.

**Hesaplama:**
```
C = V × S          (renk yoğunluğu)
h6 = H / 60°       (0–6 arası sektör)
X = C × (1 − |h6 mod 2 − 1|)   (ara bileşen)
m = V − C          (parlaklık ofseti)
```
Her sektör için (R',G',B') atanır, ardından `R = R'+m`, vs.

**Parametre yok.** RGB → HSV → RGB döngüsü görüntüyü orijinaline döndürmelidir (küçük yuvarlama hatası olabilir).

---

## 7b · RGB Kanal Ayarı

**Fonksiyon:** `rgb_kanal_ayarla(img_bgr, r_faktor=1.0, g_faktor=1.0, b_faktor=1.0)`

**Ne yapar:** Her renk kanalını bağımsız olarak bir çarpanla ölçekler.

**Formül:**
```
R_yeni = clip(R × r_faktor, 0, 255)
G_yeni = clip(G × g_faktor, 0, 255)
B_yeni = clip(B × b_faktor, 0, 255)
```

| Parametre | Aralık | Etkisi |
|---|---|---|
| `r_faktor` | 0.0 … 2.0 | 0=kırmızı kanalı tamamen söner (cyan tonu). 2=kırmızı iki kat artar (kırmızımsı). |
| `g_faktor` | 0.0 … 2.0 | 0=yeşil söner (mor tonu). 2=yeşil iki kat artar (yeşilimsi). |
| `b_faktor` | 0.0 … 2.0 | 0=mavi söner (sarımsı). 2=mavi iki kat artar (mavimsi). |

---

## 8 · Prism Renk Filtresi

**Fonksiyon:** `prism_filtre(img, karisim=1.0)`

**Ne yapar:** Her pikselin parlaklık değerini görünür ışık spektrumundaki bir renge eşler. Koyu pikseller kırmızı, orta pikseller yeşil, açık pikseller mor-mavi tona döner.

**Parlaklık → Ton eşlemesi:**
```
H = (L / 255) × 300°    (0°=Kırmızı → 300°=Mor)
S = 0.95, V = 0.88 (sabit)
```

Bu hesap bir 256 girişli LUT (Look-Up Table) olarak önceden yapılır; her piksel için LUT'tan renk okunur — çok hızlıdır.

**Karışım formülü:**
```
sonuc = karisim × prism_renk + (1 − karisim) × orijinal
```

| Parametre | Aralık | Etkisi |
|---|---|---|
| `karisim` | 0.0 … 1.0 | 0.0=orijinal görüntü (prism etkisi yok). 0.5=orijinal ve spektrum rengi %50 karışımı. 1.0=tam spektrum dönüşümü. |

---

## 9 · Lines Renk Filtresi

**Fonksiyon:** `lines_filtre(img, band_sayisi=8)`

**Ne yapar:** Parlaklık değerlerini `N` eşit bantlara böler; her banda spektrumdan farklı bir düz renk atar. Sonuç, termal kamera görüntüsüne benzer keskin bantlı yanlış-renk (false-color) efekti.

**Hesaplama:**
```
k = floor(L / (256 / N))    bant indeksi (0 … N−1)
H = (k / N) × 360°
S = 0.90, V = 0.85
```

| Parametre | Aralık | Etkisi |
|---|---|---|
| `band_sayisi` | 2 … 16 | **2–3:** Çok kaba, büyük renkli alanlar. **8:** Dengeli, belirgin çizgili görünüm. **16:** İnce bantlar, gerçek termik kamera efekti. |

Lines ve Prism arasındaki fark: Prism sürekli bir spektrum geçişi yapar (smooth); Lines keskin kesimli bant sınırları oluşturur (discrete).

---

## 10 · Histogram ve Histogram Germe

### Histogram Hesaplama
**Fonksiyon:** `histogram_hesapla(gray_img)`

Her 0–255 gri seviyesi için görüntüde kaç piksel olduğunu sayar. Sonuç 256 elemanlı bir dizidir.

```
hist[i] = görüntüde değeri tam olarak i olan piksel sayısı
```

### Histogram Germe (Contrast Stretching)
**Fonksiyon:** `histogram_germe(gray_img)`

Görüntünün mevcut piksel aralığını tam 0–255 aralığına yayar. Düşük kontrastlı görüntülerde çok etkilidir.

**Formül:**
```
piksel_yeni = (piksel − min) / (max − min) × 255
```

Örnek: Görüntüde piksel değerleri 80–180 arasındaysa (100 birimlik aralık), germe sonrası bu değerler 0–255'e (255 birimlik aralık) yayılır.

**Parametre yok.** Uygulama hem orijinal hem gerilmiş görüntüyü, hem de iki histogramı yan yana gösterir.

---

## 11 · Görüntü Çıkarma

**Fonksiyon:** `goruntu_cikarma(img1, img2)`

**Ne yapar:** İki görüntü arasındaki piksel piksel mutlak farkı hesaplar. Değişmeyen bölgeler siyah, değişen bölgeler parlak görünür.

**Formül:**
```
fark[y, x] = |img1[y, x] − img2[y, x]|
```

⚠️ **Neden int32 kullanılır?** `uint8` (0–255) veri tipinde negatif sonuç taşar (örn. 50–100 = 206 olur). `int32`'ye çevrilince gerçek negatif değer elde edilir, ardından mutlak değer alınır.

**İki görüntü gerektirir.** Farklı boyuttaysa ortak küçük boyut kullanılır.

---

## 12 · Görüntü Çarpma

**Fonksiyon:** `goruntu_carpma(img1, img2)`

**Ne yapar:** İki görüntü piksel piksel çarpılır. Maskeleme için kullanışlıdır: bir görüntünün siyah bölgeleri diğerini de siler.

**Formül:**
```
sonuc[y, x] = (img1[y, x] × img2[y, x]) / 255
```

255'e bölme normalizasyon içindir: iki 0–255 değeri çarpılınca 65025'e kadar çıkabilir; 255'e bölerek sonucu 0–255 aralığında tutar.

**İki görüntü gerektirir.**

---

## 13 · Kontrast Ayarı

**Fonksiyon:** `kontrast_ayarla(img, faktor=0.5)`

**Ne yapar:** Görüntünün kontrastını 128 değeri etrafında artırır veya azaltır.

**Formül:**
```
piksel_yeni = 128 + faktor × (piksel − 128)
```

128 "pivot noktası"dır — tam gri değer hiç değişmez. Diğer değerler bu noktadan uzaklaşır (yüksek faktor) veya yaklaşır (düşük faktor).

| Parametre | Aralık | Etkisi |
|---|---|---|
| `faktor` | 0.0 … 2.0 | **0.0:** Tüm görüntü tam gri (128) olur — kontrast tamamen kaybolur. **1.0:** Görüntü değişmez. **2.0:** Kontrast iki kat artar, açık bölgeler daha açık, koyu bölgeler daha koyu olur. **0.0–1.0 arası:** Kontrast azalır. **1.0–2.0 arası:** Kontrast artar. |

---

## 14 · Konvolüsyon Motoru ve Filtreler

### Konvolüsyon Nedir?

Konvolüsyon, her piksel için komşularını bir ağırlık matrisiyle (kernel) çarpıp toplaması işlemidir. Farklı kernel'lar farklı efektler verir.

**Fonksiyon:** `konvolusion_float(gray_img, kernel)`

```
sonuc[y, x] = Σ Σ pencere[i,j] × kernel_flip[i,j]
               i  j
```

`kernel_flip`: Kernel 180° döndürülür (matematiksel konvolüsyon tanımı gereği). Simetrik kernel'larda (Gaussian, ortalama) fark etmez; asimetrik kernel'larda (Sobel, Motion Blur) doğru yön sağlanır.

Kenar pikseller için `mode='edge'` dolgu kullanılır (kenar pikselinin değeri kopyalanır).

### Medyan Filtresi

**Fonksiyon:** `median_filtre(gray_img, kernel_boyut=3)`

Her piksel, `kernel_boyut × kernel_boyut` komşuluğundaki piksellerin **medyanıyla** değiştirilir.

Medyan, ortalamadan farklıdır: Sıralanan değerlerin ortasındakini seçer. Bu özellik sayesinde Salt & Pepper gürültüsüne karşı çok etkilidir — tek bir aşırı değer (0 veya 255) medyanı etkilemez.

| Parametre | Seçenekler | Etkisi |
|---|---|---|
| `kernel_boyut` | 3, 5, 7, 9 | Büyük kernel: daha güçlü gürültü giderme ama daha fazla bulanıklaşma. Küçük kernel: ayrıntılar korunur ama gürültü tam giderilmez. |

### Ortalama Filtresi

**Fonksiyon:** `ortalama_filtre(gray_img, kernel_boyut=3)`

Her piksel komşuluğunun aritmetik **ortalamasıyla** değiştirilir. Gaussian yumuşatmadan daha hızlıdır ama kenar koruması yoktur.

```
kernel = [[1/9, 1/9, 1/9],    (3×3 için)
           [1/9, 1/9, 1/9],
           [1/9, 1/9, 1/9]]
```

---

## 15 · Çift Eşikleme

**Fonksiyon:** `cift_esikleme(gray_img, dusuk=80, yuksek=180)`

**Ne yapar:** Görüntüyü iki eşik değeriyle üç seviyeye böler.

```
piksel < dusuk                     → 0   (siyah)
dusuk ≤ piksel ≤ yuksek           → 128 (gri)
piksel > yuksek                    → 255 (beyaz)
```

| Parametre | Aralık | Etkisi |
|---|---|---|
| `dusuk` | 0–254 | Siyah-gri sınırı. Düşürülürse daha fazla piksel gri bölgeye girer. |
| `yuksek` | 1–255 | Gri-beyaz sınırı. Yükseltilirse daha fazla piksel gri bölgede kalır. |

`dusuk` değeri `yuksek`'ten küçük olmalıdır, aksi hâlde uygulama hata verir.

---

## 16 · Canny Kenar Bulma

**Fonksiyon:** `canny_kenar_bulma(gray_img, dusuk_esik=50, yuksek_esik=150, sigma=1.4)`

Canny en gelişmiş kenar bulma algoritmalarından biridir. **5 adımda** çalışır:

### Adım 1: Gaussian Yumuşatma
Gürültüyü azaltmak için görüntü Gaussian kernel ile yumuşatılır.

```
G(x,y) = (1 / 2πσ²) × e^(−(x² + y²) / 2σ²)
```

`sigma` büyüdükçe yumuşatma artar → küçük gürültülü kenarlar kaybolur ama büyük kenarlar daha belirgin kalır.

### Adım 2: Sobel Gradyan Hesaplama
Yumuşatılmış görüntüye x ve y yönünde Sobel filtresi uygulanır:

```
Kx = [[-1, 0, 1],     Ky = [[ 1,  2,  1],
      [-2, 0, 2],           [ 0,  0,  0],
      [-1, 0, 1]]           [-1, -2, -1]]

G = sqrt(Ix² + Iy²)      (gradyan büyüklüğü = kenar gücü)
θ = arctan2(Iy, Ix)      (gradyan yönü)
```

### Adım 3: Maksimum Olmayan Baskılama (Non-Maximum Suppression)
Kenarları 1 piksel kalınlığına indirgir. Her piksel, gradyan yönündeki iki komşusundan büyükse korunur; küçükse sıfırlanır. Bu adım geniş, bulanık kenar bantlarını keskin çizgilere dönüştürür.

### Adım 4: Çift Eşikleme
- `nms ≥ yuksek_esik` → **Güçlü kenar** (255)
- `dusuk_esik ≤ nms < yuksek_esik` → **Zayıf kenar** (75)
- `nms < dusuk_esik` → **Kenar değil** (0)

### Adım 5: Histerezis ile Kenar Takibi
Zayıf kenar pikselleri, 8-komşuluğunda en az bir güçlü kenar pikseli varsa gerçek kenar kabul edilir; yoksa silinir. Bu adım kopuk kenar parçalarını birleştirir.

| Parametre | Aralık | Etkisi |
|---|---|---|
| `dusuk_esik` | 1–200 | Düşürülürse daha fazla zayıf kenar korunur, gürültülü kenarlar artar. |
| `yuksek_esik` | 1–400 | Yükseltilirse sadece çok güçlü kenarlar algılanır, daha temiz ama eksik sonuç. |
| `sigma` | 0.5–3.0 | Yüksek sigma: Güçlü yumuşatma → ince detaylar kaybolur, ana kenarlar net kalır. Düşük sigma: Az yumuşatma → daha fazla kenar bulunur ama gürültüye duyarlıdır. |

---

## 17 · Salt & Pepper Gürültüsü + Filtre

**Fonksiyon:** `salt_pepper_gurultu(img, yogunluk=0.05)`

**Ne yapar:** Görüntüye rastgele siyah ve beyaz noktalar (tuz-biber gürültüsü) ekler.

Her piksel için 0–1 arasında rastgele sayı üretilir:
- Sayı `< yogunluk/2` ise → piksel siyah (biber / pepper)
- Sayı `∈ [yogunluk/2, yogunluk)` ise → piksel beyaz (tuz / salt)

| Parametre | Aralık | Etkisi |
|---|---|---|
| `yogunluk` | 0.01–0.30 | Gürültülü piksel oranı. 0.05 = %5 piksel. 0.30 = %30 piksel (görüntü neredeyse tanınmaz olur). |
| `filtre` | median / mean / sadece gürültü | Gürültü eklendikten sonra uygulanacak filtre. `sadece gürültü` seçilirse filtrelenmemiş sonuç gösterilir. |
| `kernel` | 3, 5, 7 | Filtre kernel boyutu. Büyük kernel daha güçlü temizleme yapar. |

**Medyan filtresi** Salt & Pepper gürültüsü için tercih edilen seçenektir çünkü tek aşırı değer medyanı etkilemez. Ortalama filtresi gürültü değerini komşulara yayar.

---

## 18 · Motion Blur

**Fonksiyon:** `motion_blur(img, boyut=15, aci_derece=0)`

**Ne yapar:** Belirli bir yönde hareket bulanıklığı efekti oluşturur. Uzun pozlu fotoğraflarda oluşan bulanıklığı simüle eder.

**Kernel oluşturma:**
`boyut × boyut` sıfır matrisi oluşturulur. Merkezden `aci_derece` yönünde bir çizgi çizilir ve bu çizgi üzerindeki hücreler 1 yapılır. Ardından toplam 1 olacak şekilde normalize edilir.

Örnek — `boyut=5, aci=0°` (yatay):
```
kernel = [[0, 0, 0, 0, 0],
           [0, 0, 0, 0, 0],
           [1/5, 1/5, 1/5, 1/5, 1/5],
           [0, 0, 0, 0, 0],
           [0, 0, 0, 0, 0]]
```

| Parametre | Aralık | Etkisi |
|---|---|---|
| `boyut` | 3–30 | Bulanıklık uzunluğu (piksel). Büyük değer daha uzun hareket izi. |
| `aci` | 0°–180° | Bulanıklık yönü. 0°=yatay (araç sağa gidiyor efekti). 90°=dikey (düşme efekti). 45°=çapraz. |

---

## 19 · Morfolojik İşlemler

**Fonksiyon:** `morfoloji_isle(binary_img, islem='dilate', kernel_boyut=3)`

Morfolojik işlemler binary (siyah-beyaz) görüntüler üzerinde çalışır. Uygulama önce `binary_donusum` uygular, ardından morfolojik işlem yapar.

### Genişleme (Dilation / dilate)

Her piksel, `kernel_boyut × kernel_boyut` komşuluğunun **maksimumuna** atanır.

```
sonuc[y, x] = max(komşuluk penceresi)
```

**Etkisi:** Beyaz (1) bölgeler büyür, siyah (0) delikler küçülür. İnce çizgiler kalınlaşır.

### Aşınma (Erosion / erode)

Her piksel, komşuluğunun **minimumuna** atanır.

```
sonuc[y, x] = min(komşuluk penceresi)
```

**Etkisi:** Beyaz bölgeler küçülür, siyah bölgeler büyür. İnce çizgiler ve küçük nesneler kaybolur.

### Açma (Opening)

```
Açma = Erode → Dilate
```

Önce aşındır (küçük beyaz nesneleri sil), sonra genişlet (büyük nesneleri geri getir). **Küçük gürültü noktalarını temizler, ana nesneleri korur.**

### Kapama (Closing)

```
Kapama = Dilate → Erode
```

Önce genişlet (delikleri kapat), sonra aşındır (sınırı geri al). **Nesnelerin içindeki küçük delikleri kapatır.**

| Parametre | Seçenekler | Etkisi |
|---|---|---|
| `islem` | dilate, erode, opening, closing | Yukarıda açıklanan dört işlem. |
| `kernel_boyut` | 3, 5, 7, 9 | Yapılandırma elemanı boyutu. Büyük kernel daha güçlü etki — daha fazla büyüme/küçülme/temizleme. |

---

## Özet Tablo

| # | İşlem | Parametre(ler) | Temel Yöntem |
|---|---|---|---|
| 1 | Gri Dönüşüm | — | Ağırlıklı R/G/B toplamı |
| 2 | Binary Dönüşüm | `esik` (0–255) | Eşik karşılaştırması |
| 3 | Döndürme | `aci` (−180°…+180°) | Ters haritalama + trigonometri |
| 4 | Kırpma | `x1,y1,x2,y2` | Dizi dilimleme |
| 5 | Ölçekleme | `olcek_x`, `olcek_y` (0.1–4.0) | En Yakın Komşu interpolasyonu |
| 6 | RGB→HSV | — | Renk uzayı dönüşüm formülleri |
| 6b | HSV Kanal Ayarı | `h_ofset`, `s_faktor`, `v_faktor` | HSV kanallarını ölçekle/kaydır |
| 7 | HSV→RGB | — | Ters HSV dönüşümü |
| 7b | RGB Kanal Ayarı | `r_faktor`, `g_faktor`, `b_faktor` | Her kanalı çarpanla çarp |
| 8 | Prism Filtresi | `karisim` (0.0–1.0) | Parlaklık→Spektrum LUT + karışım |
| 9 | Lines Filtresi | `band_sayisi` (2–16) | Parlaklık bantlı LUT |
| 10 | Histogram + Germe | — | Piksel sayımı + aralık normalizasyonu |
| 11 | Görüntü Çıkarma | — | Mutlak piksel farkı |
| 12 | Görüntü Çarpma | — | Piksel çarpımı / 255 |
| 13 | Kontrast Ayarı | `faktor` (0.0–2.0) | 128 etrafında ölçekleme |
| 14 | Medyan Filtresi | `kernel` (3–9) | Kayan pencere medyanı |
| 15 | Çift Eşikleme | `dusuk`, `yuksek` | 3 seviyeli eşik |
| 16 | Canny Kenar | `dusuk_esik`, `yuksek_esik`, `sigma` | 5 adımlı Canny algoritması |
| 17 | S&P + Filtre | `yogunluk`, `filtre`, `kernel` | Rastgele gürültü + filtre |
| 18 | Motion Blur | `boyut`, `aci` | Yönlü çizgi kernel + konvolüsyon |
| 19 | Morfoloji | `islem`, `kernel` | Min/Max kayan pencere |
