"""Step 2 (v2): new child = toddler.jpg head + gold dress body from smile.jpg.
Head: rembg alpha limited to a head-shaped region (drops the man's sleeve), edge colours decontaminated
(edge pixels take the colour of the nearest solid hair/skin pixel) to kill the light halo.
Saves head.png and body.png (RGBA, body-image coords) + figure.png (combined)."""
import numpy as np, cv2
from PIL import Image
t = np.array(Image.open('toddler.jpg').convert('RGB')); a = np.array(Image.open('toddler-mask.png').convert('L')).astype(np.float32)
lt = np.load('toddler_lm.npy')[0]; ls = np.load('smile_lm.npy')[0]
H0, W0 = a.shape; yy, xx = np.mgrid[:H0, :W0]
# head region: ellipse around the face, generous for curls, then a flat cut a bit under the chin
eyes = (lt[33] + lt[263]) / 2; chin = lt[152]
fw = np.linalg.norm(lt[33] - lt[263])
cx, cy = eyes[0] + 4, eyes[1] - 0.15 * fw
ry = 2.05 * fw
rx = np.where(xx < cx, 1.75 * fw, 1.75 * fw)
ell = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
region = np.clip((1.12 - ell) / 0.12, 0, 1)
cut_y = chin[1] + 12
# cut along the jaw (head is tilted): polyline of the lower face oval, extended sideways, 10 px below
jaw_idx = [234, 93, 132, 58, 172, 136, 150, 149, 176, 148, 152, 377, 400, 378, 379, 365, 397, 288, 361, 323, 454]
jaw = lt[jaw_idx]; jaw = jaw[np.argsort(jaw[:, 0])]
jx = np.concatenate([[0], jaw[:, 0], [W0]]); jy = np.concatenate([[jaw[0, 1] + 40], jaw[:, 1], [jaw[-1, 1] + 40]])
limit = np.interp(np.arange(W0), jx, jy) + 10
region *= np.clip((limit[None, :] - yy) / 8, 0, 1)
hsv = cv2.cvtColor(t, cv2.COLOR_RGB2HSV)
sleeve = 0 * ((hsv[..., 1] < 70) & (hsv[..., 2] > 120) & ((xx < cx - 1.05 * fw) | (yy > chin[1] - 5))).astype(np.float32)   # shirt/collar only, never the hair parting
sleeve = cv2.dilate(sleeve, np.ones((5, 5), np.uint8))
a = a / 255 * region * (1 - sleeve)
left = (xx < cx - 1.05 * fw)
closed = cv2.morphologyEx(a.astype(np.float32), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
a = np.where(left, closed, a)                                   # fill the bites in the left curls
grey = left & False           # leftover blue-grey sleeve (curls are darker)
a[grey] = 0
a = cv2.morphologyEx(a, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
a = cv2.GaussianBlur(a, (0, 0), 1.0)
a = np.clip(a, 0, 1) ** 1.5                                     # thinner soft fringe (no dark rim)
# decontaminate: edge colours <- nearest solid pixel colour
solid = (a > 0.92).astype(np.uint8)
_, lab = cv2.distanceTransformWithLabels(1 - solid, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
ys, xs = np.where(solid > 0)
idx = np.zeros(lab.max() + 1, np.int64); 
# map label -> solid pixel index
lab_at_solid = lab[ys, xs]; idx[lab_at_solid] = np.arange(len(ys))
near = idx[lab]
dec = t.copy(); edge = (a > 0.01) & (a <= 0.92)
dec[edge] = t[ys[near[edge]], xs[near[edge]]]
w = np.clip((a - 0.35) / 0.5, 0, 1)[..., None]                                     # keep real colour where mostly opaque
col = (t * w + dec * (1 - w)).astype(np.uint8)
head = np.dstack([col, (a * 255).astype(np.uint8)])
# body: smile-cut without her head (cut above the choker), earring + hair strip removed
b = np.array(Image.open('smile-cut.png').convert('RGBA')).astype(np.float32)
by, bx = np.mgrid[:b.shape[0], :b.shape[1]]
keep = np.clip((by - (935 - 12)) / 12, 0, 1)
keep[(bx > 795) & (bx < 905) & (by < 950)] = 0
v = b[..., :3].max(2)
keep[(bx > 755) & (bx <= 800) & (by > 905) & (by < 952) & (v < 110)] = 0
# the original girl's chin hangs over the choker in her photo: drop her skin there (the new neck shows instead)
_hb = cv2.cvtColor(np.clip(b[..., :3], 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
skin_b = (_hb[..., 0] <= 18) & (_hb[..., 1] > 35) & (_hb[..., 1] < 150) & (_hb[..., 2] > 110) & (by > 880) & (by < 975) & (bx > 600) & (bx < 830)
skin_b = cv2.morphologyEx(skin_b.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(bool)
keep[skin_b] = 0
keep = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 2.5)
b[..., 3] *= keep
s = 0.93 * np.linalg.norm(ls[33] - ls[263]) / np.linalg.norm(lt[33] - lt[263])
tc = np.array([ls[152][0] - 6, ls[152][1] + 2])
# straighten half of the head tilt (around the chin) and lift the head so a short neck shows above the choker
tilt = np.degrees(np.arctan2(lt[263][1] - lt[33][1], lt[263][0] - lt[33][0]))
eye_d = s * np.linalg.norm(lt[33] - lt[263])
lift = 0.30 * eye_d
tc = tc + np.array([0, -lift])
R = cv2.getRotationMatrix2D((float(chin[0]), float(chin[1])), tilt * 0.5, s)     # rotate+scale about the chin
R[:, 2] += tc - chin
M = R.astype(np.float32)
np.save('head_M.npy', M)
Hb, Wb = b.shape[:2]
hw = cv2.warpAffine(head, M, (Wb, Hb), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
# --- neck: own skin tone, in shadow under the chin, hidden behind the choker/dress (body drawn over it)
pw = cv2.transform(lt[None].astype(np.float32), M)[0]
jl, jr, cw = pw[172], pw[397], pw[152]                     # jaw corners + chin (warped)
nw = 0.56 * np.linalg.norm(jr - jl)                        # neck width
ncx = (jl[0] + jr[0]) / 2 * 0.4 + cw[0] * 0.6
ntop = min(jl[1], jr[1]) - 4; nbot = 935 + 30
yy2, xx2 = np.mgrid[:Hb, :Wb]
half = nw / 2 * (1 + 0.10 * np.clip((yy2 - ntop) / max(nbot - ntop, 1), 0, 1))     # widens a little toward the shoulders
nmask = np.clip((half - np.abs(xx2 - ncx)) / 10, 0, 1) * np.clip((yy2 - ntop) / 4, 0, 1) * np.clip((nbot - yy2) / 6, 0, 1)
cheek = hw[int(pw[205][1]) - 6:int(pw[205][1]) + 6, int(pw[205][0]) - 6:int(pw[205][0]) + 6, :3].reshape(-1, 3).astype(np.float32)
cheek2 = hw[int(pw[425][1]) - 6:int(pw[425][1]) + 6, int(pw[425][0]) - 6:int(pw[425][0]) + 6, :3].reshape(-1, 3).astype(np.float32)
skin = np.median(np.concatenate([cheek, cheek2]), 0)
t = np.clip((yy2 - cw[1]) / max(nbot - cw[1], 1), 0, 1)                  # 0 right under the chin -> 1 at the choker
shade = 0.46 + 0.26 * t ** 0.7                                                 # darker under the chin
side = 1 - 0.38 * (np.abs(xx2 - ncx) / np.maximum(half, 1)) ** 1.6        # roundness: darker at the sides
neck_rgb = skin[None, None, :] * (shade * side)[..., None]
neck_rgb += np.random.default_rng(5).normal(0, 2.0, neck_rgb.shape)
na = nmask * (1 - np.clip((b[..., 3] / 255.0 - 0.6) / 0.35, 0, 1))        # only solid choker/dress stays in front
na = cv2.GaussianBlur(na.astype(np.float32), (0, 0), 2.2)
ha0 = hw[..., 3:4].astype(np.float32) / 255
comb_rgb = hw[..., :3].astype(np.float32) * ha0 + np.clip(neck_rgb, 0, 255) * (1 - ha0)
comb_a = np.maximum(hw[..., 3].astype(np.float32), na * 255)
hw = np.dstack([np.where(comb_a[..., None] > 0, comb_rgb, 0), comb_a]).clip(0, 255).astype(np.uint8)
Image.fromarray(hw, 'RGBA').save('head.png'); Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), 'RGBA').save('body.png')
ha = hw[..., 3:4].astype(np.float32) / 255
fig = b.copy(); fig[..., :3] = hw[..., :3] * ha + b[..., :3] * (1 - ha); fig[..., 3] = np.maximum(b[..., 3], hw[..., 3])
Image.fromarray(np.clip(fig, 0, 255).astype(np.uint8), 'RGBA').save('figure.png')
print('head scale', round(float(s), 3))
