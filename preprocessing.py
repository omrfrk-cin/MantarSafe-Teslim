"""Model girdisi RGB kalır. Diğer dönüşümler yalnızca laboratuvar içindir."""
import cv2 as cv
import numpy as np
from PIL import Image, ImageOps


def read_rgb(path):
    with Image.open(path) as photo:
        if photo.format not in ('JPEG', 'PNG') or min(photo.size) < 128:
            raise ValueError('Biçim geçersiz veya kısa kenar 128 pikselden küçük')
        return np.asarray(ImageOps.exif_transpose(photo).convert('RGB'))


def resize(rgb, size=160):
    return cv.resize(rgb, (size, size), interpolation=cv.INTER_AREA)


def center_crop(rgb):
    height, width = rgb.shape[:2]
    top, left = round(height * .1), round(width * .1)
    return rgb[top:height - top, left:width - left]


def laboratory(rgb, threshold=127, block=21, bias=5):
    """Sabit, otomatik ve yerel eşikleri aynı gri görüntüde karşılaştır."""
    gray = cv.cvtColor(rgb, cv.COLOR_RGB2GRAY)
    blur = cv.GaussianBlur(gray, (5, 5), 0)
    out = dict(rgb=rgb, gray=gray,
               blur=blur, canny=cv.Canny(blur, 60, 150))
    for name in ('BINARY', 'BINARY_INV', 'TRUNC', 'TOZERO', 'TOZERO_INV',
                 'OTSU', 'TRIANGLE'):
        mode = getattr(cv, 'THRESH_' + name)
        out[name] = cv.threshold(blur, threshold, 255, mode)[1]
    for name in ('MEAN', 'GAUSSIAN'):
        method = getattr(cv, 'ADAPTIVE_THRESH_' + name + '_C')
        out[name] = cv.adaptiveThreshold(blur, 255, method, cv.THRESH_BINARY, block, bias)
    return out


def histogram(rgb):
    return np.stack([cv.calcHist([rgb], [i], None, [256], [0, 256]).ravel()
                     for i in range(3)])
