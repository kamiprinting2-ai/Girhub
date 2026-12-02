"""Foam board photo: new clean studio background (natural white wall + light floor) with soft shadows."""
import numpy as np, cv2
from PIL import Image
im = np.array(Image.open('original.jpg').convert('RGB')).astype(np.float32)
a = np.array(Image.open('mask.png').convert('L')).astype(np.float32) / 255
H, W = a.shape
a = cv2.GaussianBlur(np.clip((a - 0.5) * 3 + 0.5, 0, 1), (0, 0), 0.8)    # tight clean edge
yy, xx = np.mgrid[:H, :W].astype(np.float32)
# wall: soft sage-grey with light from the upper left, floor: warm light beige, soft horizon
floor_y = 1640.0
wall = np.dstack([np.full((H, W), c, np.float32) for c in (240, 240, 237)])
light = 1 + 0.06 * (1 - np.clip(np.hypot((xx - W * 0.3) / W, (yy - H * 0.2) / H) / 0.9, 0, 1)) - 0.05 * (yy / H)
wall *= light[..., None]
floor = np.dstack([np.full((H, W), c, np.float32) for c in (226, 223, 217)]) * (1 - 0.06 * np.clip((yy - floor_y) / 150, 0, 1))[..., None]
t = np.clip((yy - floor_y) / 22, 0, 1)[..., None]
bg = wall * (1 - t) + floor * t
# shadow cast on the wall (boards lean on it): mask shifted right/down, blurred
sh = np.zeros_like(a); M = np.float32([[1, 0, 38], [0, 1, 18]]); sh = cv2.warpAffine(a, M, (W, H))
sh = cv2.GaussianBlur(sh, (0, 0), 30) * 0.22
# contact shadow on the floor under the bottom edges
cols = np.where(a.max(0) > 0.5)[0]
bot = np.array([np.where(a[:, c] > 0.5)[0].max() if a[:, c].max() > 0.5 else 0 for c in range(W)], np.float32)
contact = np.zeros_like(a)
for c in cols:
    y0 = int(bot[c]); contact[max(0, y0 - 6):min(H, y0 + 14), c] = 1
contact = cv2.GaussianBlur(contact, (0, 0), 9) * 0.55
shade = np.clip(sh + contact, 0, 0.6)[..., None]
bg = bg * (1 - shade) + np.array([60, 58, 48], np.float32) * shade
noise = np.random.default_rng(3).normal(0, 1.6, (H, W, 1))
bg = bg + noise
# the phone photo is a bit dark/grey: brighten the boards and warm them a touch (their real white)
im = np.clip(im * 1.25 + np.array([2, 0, -2], np.float32), 0, 255)
out = im * a[..., None] + bg * (1 - a[..., None])
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save('boards-new-bg.jpg', quality=95)
print('done', W, H)
