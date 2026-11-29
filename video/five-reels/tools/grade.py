"""Grade a set of photos into one consistent look (warm cream, soft contrast, same grain and vignette)
and crop them to 1080x1350. usage: python3 -I grade.py SRC_DIR OUT_DIR"""
import sys, os, random
from PIL import Image, ImageEnhance, ImageFilter, ImageChops
import numpy as np
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
# name: (source file, focus x 0..1, focus y 0..1, zoom)
PICK = {
 'cards-blank': ('c03.jpg', .55, .45, 1.0), 'thanks-tulips': ('c07.jpg', .6, .5, 1.0), 'thanks-kraft': ('c09.jpg', .6, .55, 1.0),
 'wedding-1': ('c10.jpg', .5, .5, 1.0), 'wedding-2': ('c11.jpg', .5, .5, 1.0), 'wedding-3': ('c12.jpg', .5, .45, 1.0),
 'tags': ('c13.jpg', .5, .5, 1.0), 'gift-tag': ('c14.jpg', .55, .5, 1.0), 'jars': ('c17.jpg', .5, .55, 1.0),
 'boxes': ('c20.jpg', .5, .55, 1.0), 'kraft-box': ('c21.jpg', .5, .55, 1.1), 'notebooks': ('c25.jpg', .5, .5, 1.0),
 'kraft-bag': ('c29.jpg', .5, .5, 1.0), 'toppers-pink': ('c31.jpg', .5, .5, 1.0), 'toppers-cup': ('c32.jpg', .5, .6, 1.0),
 'menus': ('c35.jpg', .5, .55, 1.0), 'printer': ('c36.jpg', .62, .55, 1.15),
 'own-cups': ('own/cups.jpg', .45, .55, 1.0), 'own-sticker': ('own/sticker.jpg', .5, .5, 1.0),
 'own-sheet': ('own/sheet.jpg', .5, .45, 1.0), 'own-toppers': ('own/toppers.jpg', .45, .6, 1.0),
}
W, H = 1080, 1350
def crop(im, fx, fy, z):
    r = max(W / im.width, H / im.height) * z
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = min(max(0, round(fx * im.width - W / 2)), im.width - W); y = min(max(0, round(fy * im.height - H / 2)), im.height - H)
    return im.crop((x, y, x + W, y + H))
yy, xx = np.mgrid[0:H, 0:W]; vig = 1 - 0.22 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.2
vig = np.clip(vig, 0.72, 1)[..., None]
rng = np.random.default_rng(3); grain = rng.normal(0, 5.5, (H, W, 1))
cream = np.array([237, 227, 211], float)
for name, (f, fx, fy, z) in PICK.items():
    im = crop(Image.open(os.path.join(src, f)).convert('RGB'), fx, fy, z)
    im = ImageEnhance.Color(im).enhance(0.82); im = ImageEnhance.Contrast(im).enhance(0.92)
    a = np.asarray(im, float)
    a = a * 0.86 + cream * 0.14            # warm cream wash
    a = 18 + a * (1 - 18 / 255)            # lifted blacks (matte)
    a[..., 0] *= 1.02; a[..., 2] *= 0.96   # same warm white balance
    a = a * vig + grain
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(out, name + '.jpg'), quality=90)
    print(name)
