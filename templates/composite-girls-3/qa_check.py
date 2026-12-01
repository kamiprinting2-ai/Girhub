"""QA: compare the added child's face with the real girls in the same photo (light, colour, sharpness, grain, light direction, edge halo)."""
import numpy as np, cv2
from PIL import Image
F = np.array(Image.open('final.png').convert('RGB'))
lab = cv2.cvtColor(F, cv2.COLOR_RGB2LAB).astype(np.float32); g = cv2.cvtColor(F, cv2.COLOR_RGB2GRAY).astype(np.float32)
lt = np.load('toddler_lm.npy')[0]; M = np.load('head_M.npy')
scale, ox, oy = np.load('place.npy')
pw = cv2.transform(lt[None].astype(np.float32), M)[0] * scale + [ox, oy]      # new girl landmarks in the final image
def cheeks(p, r):  # two cheek boxes from landmark points 205 / 425
    return [(int(p[i][0]) - r, int(p[i][1]) - r, int(p[i][0]) + r, int(p[i][1]) + r) for i in (205, 425)]
new = cheeks(pw, 9)
ls = np.load('scene_lm.npy')[0]
left = cheeks(ls, 9)                                          # smiling left girl (real body, real light)
mid = [(1105, 720, 1123, 738), (1205, 720, 1223, 738)]        # middle girl cheeks
right = [(1430, 830, 1448, 848), (1520, 830, 1538, 848)]       # right girl cheeks
def stats(boxes):
    px = np.concatenate([lab[y0:y1, x0:x1].reshape(-1, 3) for x0, y0, x1, y1 in boxes])
    hp = np.concatenate([(g - cv2.GaussianBlur(g, (0, 0), 1.5))[y0:y1, x0:x1].ravel() for x0, y0, x1, y1 in boxes])
    lap = np.concatenate([cv2.Laplacian(g, cv2.CV_32F)[y0:y1, x0:x1].ravel() for x0, y0, x1, y1 in boxes])
    Lr = [lab[y0:y1, x0:x1, 0].mean() for x0, y0, x1, y1 in boxes]
    return px.mean(0), hp.std(), lap.var(), Lr[1] - Lr[0]
print('%-12s %6s %6s %6s %7s %7s %9s' % ('face', 'L', 'a', 'b', 'grain', 'sharp', 'L(r-l)'))
for n, bx in [('NEW girl', new), ('left girl', left), ('middle', mid), ('right', right)]:
    m, gn, sh, d = stats(bx); print('%-12s %6.1f %6.1f %6.1f %7.2f %7.1f %9.1f' % (n, m[0], m[1], m[2], gn, sh, d))
# halo: brightness just outside vs just inside the head edge
ha = np.array(Image.open('layer-L3-new-child.png'))[..., 3] > 128
ring_out = cv2.dilate(ha.astype(np.uint8), np.ones((5, 5))) .astype(bool) & ~ha
ring_out2 = cv2.dilate(ha.astype(np.uint8), np.ones((15, 15))).astype(bool) & ~cv2.dilate(ha.astype(np.uint8), np.ones((9, 9))).astype(bool)
print('edge halo (L just outside - L further out): %.1f' % (lab[..., 0][ring_out].mean() - lab[..., 0][ring_out2].mean()))
eye_new = np.linalg.norm(pw[33] - pw[263]); eye_left = np.linalg.norm(ls[33] - ls[263])
print('eye distance new/left: %.2f' % (eye_new / eye_left))
