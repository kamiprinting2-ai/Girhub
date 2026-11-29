"""Step 2: build the new child: toddler.jpg head + the gold dress body from smile.jpg (smile-cut.png).
Output figure.png (RGBA, body-image coordinates)."""
import numpy as np, cv2
from PIL import Image
# --- toddler head mask
t = np.array(Image.open('toddler.jpg').convert('RGB')); tm = np.array(Image.open('toddler-mask.png').convert('L')).astype(np.float32)
hsv = cv2.cvtColor(t, cv2.COLOR_RGB2HSV)
lt = np.load('toddler_lm.npy')[0]
chin = lt[152]
white = (hsv[..., 1] < 40) & (hsv[..., 2] > 150)            # man's sleeve + collar
tm[white] = 0
yy, xx = np.mgrid[:t.shape[0], :t.shape[1]]
cut_y = chin[1] + 14                                          # a little neck under the chin
tm[yy > cut_y] = 0
tm[(xx < 150)] = 0                                            # far-left = man's shirt/arm
# light sleeve fringe at the left edge of the hair: drop light low-saturation pixels left of the face
fr = (hsv[..., 1] < 80) & (hsv[..., 2] > 105) & (xx < lt[33][0] - 105)
tm[fr] = 0
tm = cv2.morphologyEx(tm, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
tm = cv2.morphologyEx(tm, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))   # refill small holes in the curls
# keep only the biggest blob (the head)
n, lab, st, _ = cv2.connectedComponentsWithStats((tm > 128).astype(np.uint8))
big = 1 + np.argmax(st[1:, 4]); tm = np.where(lab == big, tm, 0)
# soften the neck cut
fade = np.clip((cut_y - yy) / 12, 0, 1); tm = tm * fade
head = np.dstack([t, tm.astype(np.uint8)])
# --- body: smile-cut minus her head (hair/face/earrings) above the choker
b = np.array(Image.open('smile-cut.png').convert('RGBA')).astype(np.float32)
ls = np.load('smile_lm.npy')[0]
by = np.mgrid[:b.shape[0], :b.shape[1]][0]; bx = np.mgrid[:b.shape[0], :b.shape[1]][1]
choker_top = 935
keep = np.clip((by - (choker_top - 12)) / 12, 0, 1)            # remove everything above the choker
# earrings hang below the cut beside the neck: clear two boxes (wall behind them)
# old girl's earring + hair strip right of the choker (below the cut line)
keep[(bx > 795) & (bx < 905) & (by < 950)] = 0
v = b[..., :3].max(2)
keep[(bx > 755) & (bx <= 800) & (by > 905) & (by < 952) & (v < 110)] = 0      # dark hair bit beside the choker end
keep = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 2.5)
b[..., 3] *= keep
# --- place head: toddler chin -> just above body chin, eye distance 0.95 x the original girl's
s = 0.93 * np.linalg.norm(ls[33] - ls[263]) / np.linalg.norm(lt[33] - lt[263])
target_chin = np.array([ls[152][0] - 6, ls[152][1] + 2])
M = np.float32([[s, 0, target_chin[0] - s * chin[0]], [0, s, target_chin[1] - s * chin[1]]])
H, W = b.shape[:2]
hw = cv2.warpAffine(head, M, (W, H), flags=cv2.INTER_LANCZOS4, borderValue=(0, 0, 0, 0)).astype(np.float32)
a = hw[..., 3:4] / 255
fig = b.copy()
fig[..., :3] = hw[..., :3] * a + b[..., :3] * (1 - a)
fig[..., 3] = np.maximum(b[..., 3], hw[..., 3])
Image.fromarray(np.clip(fig, 0, 255).astype(np.uint8), 'RGBA').save('figure.png')
np.save('figure_face.npy', np.array([target_chin[0], target_chin[1] - s * (chin[1] - lt[1, 1])]))
print('head scale', round(float(s), 3))
