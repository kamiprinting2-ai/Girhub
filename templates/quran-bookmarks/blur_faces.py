"""Blur the children's faces (owner's request, 2026-12-05). Ellipses (cx, cy, rx, ry) in original image pixels."""
import numpy as np, cv2
from PIL import Image
FACES = {
 '01-design.jpg': [(1040, 666, 150, 170), (1622, 633, 155, 165), (562, 575, 105, 125)],
 '02-making.jpg': [(418, 100, 135, 140), (750, 225, 70, 80), (1025, 525, 160, 150), (900, 937, 85, 85)],
 '04-gift.jpg':   [(460, 345, 95, 115), (985, 345, 65, 80), (745, 1110, 80, 95), (1085, 1390, 75, 120)],
 '03-ready.jpg':  [(537, 112, 100, 115), (220, 850, 95, 115), (500, 985, 115, 150), (725, 1190, 140, 150), (975, 1480, 120, 130)],
}
for f, faces in FACES.items():
    im = np.array(Image.open(f).convert('RGB')).astype(np.float32)
    H, W = im.shape[:2]; yy, xx = np.mgrid[:H, :W]
    mask = np.zeros((H, W), np.float32)
    for cx, cy, rx, ry in faces:
        d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        mask = np.maximum(mask, np.clip((1.15 - d) / 0.3, 0, 1))
    blur = cv2.GaussianBlur(im, (0, 0), 28)
    blur = cv2.GaussianBlur(blur, (0, 0), 14)
    out = im * (1 - mask[..., None]) + blur * mask[..., None]
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(f.replace('.jpg', '-blur.jpg'), quality=95)
    print('ok', f)
