# Basic Image Processing

A web-based image processing application where **19 algorithms are implemented from scratch** using only NumPy — no OpenCV filters, no scikit-image, no shortcuts. Every convolution, every color space conversion, every morphological operation is written at the pixel/matrix level.

> **Türkçe özet:** 19 temel görüntü işleme yöntemini hazır filtre kullanmadan, yalnızca NumPy ile uygulayan web tabanlı bir projedir. Yöntemlerin matematiksel açıklamaları [`anlatim.md`](anlatim.md) dosyasındadır.

## Features

| # | Operation | Parameters |
|---|-----------|-----------|
| 1 | Grayscale Conversion | — |
| 2 | Binary Thresholding | threshold (0–255) |
| 3 | Image Rotation | angle (−180°…+180°) |
| 4 | Image Cropping | x1, y1, x2, y2 |
| 5 | Zoom / Scale | scale_x, scale_y (0.1–4.0) |
| 6 | RGB → HSV | — |
| 6b | HSV Channel Adjustment | hue offset, saturation & value factors |
| 7 | HSV → RGB | — |
| 7b | RGB Channel Adjustment | r, g, b factors |
| 8 | Prism Color Filter | blend (0.0–1.0) |
| 9 | Lines Color Filter | band count (2–16) |
| 10 | Histogram + Stretching | — |
| 11 | Image Subtraction | requires 2 images |
| 12 | Image Multiplication | requires 2 images |
| 13 | Contrast Adjustment | factor (0.0–2.0) |
| 14 | Median Filter (Convolution) | kernel (3–9) |
| 15 | Double Thresholding | low, high |
| 16 | Canny Edge Detection | low threshold, high threshold, sigma |
| 17 | Salt & Pepper Noise + Filter | density, filter type, kernel |
| 18 | Motion Blur | size, angle |
| 19 | Morphological Operations | dilate / erode / opening / closing |

## Implementation Philosophy

All algorithms in `algoritmalar.py` are built purely from NumPy arrays, loops, and mathematical formulas:

- **Canny edge detection** — full 5-step pipeline: Gaussian smoothing → Sobel gradients → Non-Maximum Suppression → Double Thresholding → Hysteresis
- **Color space conversions** — RGB↔HSV using direct formulas, not library calls
- **Convolution engine** — uses `sliding_window_view` for vectorized correlation; kernel is flipped 180° for true mathematical convolution
- **Morphological ops** — min/max sliding window over binary images
- **Nearest-neighbor interpolation** — inverse mapping for rotation and scaling

## Stack

- **Backend:** Python, Flask
- **Image processing:** NumPy only (`algoritmalar.py`)
- **I/O layer:** OpenCV (decode/encode images, not processing)
- **Histograms:** Matplotlib
- **Frontend:** Vanilla HTML/CSS/JS

## Getting Started

**1. Clone the repository and install dependencies**

```bash
git clone https://github.com/ismailesatucmak/basic_image_precessing.git
cd basic_image_precessing
pip install -r requirements.txt
```

**2. Run the server**

```bash
python app.py
```

**3. Open in browser**

```
http://localhost:5000
```

## Usage

1. Upload an image using the **Image 1** slot (drag & drop or file picker)
2. For operations requiring two images (subtraction, multiplication), upload a second image to **Image 2**
3. Select an operation from the list
4. Adjust parameters with the sliders/dropdowns
5. Click **Apply**
6. Use **"Use Result as Input"** to chain operations together
7. Use **Reset** to go back to the original image

Standard test images are included in `standard_test_images/` (lena, baboon, cameraman, peppers, etc.).

## Project Structure

```
basic_image_precessing/
├── app.py                  # Flask server + operation dispatcher
├── algoritmalar.py         # All 19 image processing algorithms (NumPy only)
├── requirements.txt
├── templates/
│   └── index.html
├── static/
│   ├── app.js
│   └── style.css
└── standard_test_images/   # Classic test images (lena, baboon, cameraman…)
```

## Requirements

```
opencv-python>=4.5
numpy>=1.21
matplotlib>=3.4
flask>=3.0
```

## Algorithm Documentation

See [`anlatim.md`](anlatim.md) for detailed Turkish-language documentation covering the mathematical background of every algorithm, parameter effects, and implementation notes.

## License

Released under the [MIT](LICENSE) license. The sample images in `standard_test_images` are not covered by this license; they belong to their respective owners.

**Author:** [İsmail Esat Uçmak](https://github.com/ismailesatucmak)
