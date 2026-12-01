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
# outside the jaw (ears, earlobes, earring, curls under the ears) the cut drops well below the earlobes
jx = np.concatenate([[0, jaw[0, 0] - 6], jaw[:, 0], [jaw[-1, 0] + 6, W0]])
jy = np.concatenate([[jaw[0, 1] + 75, jaw[0, 1] + 70], jaw[:, 1], [jaw[-1, 1] + 85, jaw[-1, 1] + 90]])
limit = np.interp(np.arange(W0), jx, jy) + 10
# left earlobe joins the neck a bit inside the first jaw point: keep that join (no V notch under the lobe)
_xs = np.arange(W0); _w = np.clip((jaw[0, 0] + 22 - _xs) / 10, 0, 1)
limit = np.maximum(limit, _w * (jaw[0, 1] + 72))
region *= np.clip((limit[None, :] - yy) / 8, 0, 1)
hsv = cv2.cvtColor(t, cv2.COLOR_RGB2HSV)
# real neck of the toddler (her own skin under the chin, down to the collar) -> added after the region cut
_nb = (xx > 495) & (xx < 766) & (yy > chin[1] - 70) & (yy < 990)
_sk = _nb & (hsv[..., 0] <= 19) & (hsv[..., 1] > 58) & (hsv[..., 1] < 165) & (hsv[..., 2] > 85) & (hsv[..., 2] < 235)
_sk = cv2.morphologyEx(_sk.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
_sk = cv2.morphologyEx(_sk, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
_n, _lb, _st, _ = cv2.connectedComponentsWithStats(_sk)
neck = (_lb == 1 + int(np.argmax(_st[1:, 4]))).astype(np.uint8)
neck = cv2.erode(neck, np.ones((3, 3), np.uint8))
neck = cv2.GaussianBlur(neck.astype(np.float32), (0, 0), 2.2)
# the side of a neck turns away from the light: darken the skin near the neck's outer edge (not near the face)
_in = cv2.distanceTransform((neck > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
_side = np.clip(1 - _in / 14, 0, 1) * (neck > 0.02) * (yy > chin[1] + 5)
t = (t.astype(np.float32) * (1 - 0.28 * _side[..., None])).astype(np.uint8)
sleeve = 0 * ((hsv[..., 1] < 70) & (hsv[..., 2] > 120) & ((xx < cx - 1.05 * fw) | (yy > chin[1] - 5))).astype(np.float32)   # shirt/collar only, never the hair parting
sleeve = cv2.dilate(sleeve, np.ones((5, 5), np.uint8))
a = a / 255 * region * (1 - sleeve)
a = np.maximum(a, neck)
left = (xx < cx - 1.05 * fw)
closed = cv2.morphologyEx(a.astype(np.float32), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
a = np.where(left, closed, a)                                   # fill the bites in the left curls
grey = left & False           # leftover blue-grey sleeve (curls are darker)
a[grey] = 0
# ears: rembg leaves the earlobes half transparent (dark background behind them) -> make the whole ear solid,
# earlobe and gold earring included: skin/gold pixels inside a box around each ear, holes filled
for (x0, y0, x1, y1) in [(325, 645, 432, 778), (762, 550, 845, 745)]:
    sub = hsv[y0:y1, x0:x1].astype(np.int32)
    skin = ((sub[..., 0] <= 25) | (sub[..., 0] >= 170)) & (sub[..., 1] > 25) & (sub[..., 2] > 95)
    goldp = (sub[..., 0] >= 12) & (sub[..., 0] <= 35) & (sub[..., 1] > 90) & (sub[..., 2] > 110)
    m = ((skin | goldp) & (a[y0:y1, x0:x1] > 0.05)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    fill = np.zeros_like(m); cv2.drawContours(fill, [c for c in cnts if cv2.contourArea(c) > 150], -1, 1, -1)
    fill = cv2.GaussianBlur(fill.astype(np.float32), (0, 0), 1.2)
    a[y0:y1, x0:x1] = np.maximum(a[y0:y1, x0:x1], fill * (ell[y0:y1, x0:x1] < 1.12))
# light background caught between the left ear and the curl under it -> out
_bx = (xx > 290) & (xx < 350) & (yy > 680) & (yy < 735) & (hsv[..., 2] > 140) & (hsv[..., 1] < 70)
a[cv2.dilate(_bx.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 0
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
keep[(bx > 796) & (bx < 848) & (by < 1002)] = 0      # her right earring hangs down to the shoulder
keep[(bx > 562) & (bx < 608) & (by < 958)] = 0       # her left earring / hair beside the neck
v = b[..., :3].max(2)
keep[(bx > 755) & (bx <= 800) & (by > 905) & (by < 952) & (v < 110)] = 0
# the original girl's chin hangs over the choker in her photo: drop her skin there (the new neck shows instead)
_hb = cv2.cvtColor(np.clip(b[..., :3], 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
skin_b = (_hb[..., 0] <= 18) & (_hb[..., 1] > 35) & (_hb[..., 1] < 150) & (_hb[..., 2] > 110) & (by > 880) & (by < 975) & (bx > 600) & (bx < 830)
skin_b = cv2.morphologyEx(skin_b.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(bool)
keep[skin_b] = 0
keep = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 2.5)
_hb2 = cv2.cvtColor(np.clip(b[..., :3], 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
gold = (_hb2[..., 0] >= 14) & (_hb2[..., 0] <= 34) & (_hb2[..., 1] > 120) & (_hb2[..., 2] > 120)
gold &= (by > 860) & (by < 990) & (bx > 585) & (bx < 845)
gold = cv2.morphologyEx(gold.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
gold = cv2.morphologyEx(gold, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
n_, lab_, st_, _ = cv2.connectedComponentsWithStats(gold)
big = [1 + int(np.argmax(st_[1:, 4]))]                                   # the choker only (drops earrings)
choker = np.isin(lab_, big).astype(np.float32)
choker = cv2.GaussianBlur(choker, (0, 0), 1.0)
Image.fromarray((choker * 255).astype(np.uint8)).save('choker_mask.png')
b[..., 3] *= keep
s = 1.12 * np.linalg.norm(ls[33] - ls[263]) / np.linalg.norm(lt[33] - lt[263])
tc = np.array([ls[152][0] - 6, ls[152][1] - 10])   # chin just at the top of the choker, her own neck behind it
# straighten half of the head tilt (around the chin) and lift the head so a short neck shows above the choker
tilt = np.degrees(np.arctan2(lt[263][1] - lt[33][1], lt[263][0] - lt[33][0]))
eye_d = s * np.linalg.norm(lt[33] - lt[263])
lift = 0.0
tc = tc + np.array([0, -lift])
R = cv2.getRotationMatrix2D((float(chin[0]), float(chin[1])), tilt * 0.5, s)     # rotate+scale about the chin
R[:, 2] += tc - chin
M = R.astype(np.float32)
np.save('head_M.npy', M)
Hb, Wb = b.shape[:2]
hw = cv2.warpAffine(head, M, (Wb, Hb), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
# her neck goes INTO the dress: nothing of the head layer below the choker's lower edge
_cmk = choker > 0.5; _cols = np.where(_cmk.any(0))[0]
_bot = np.array([np.where(_cmk[:, c])[0].max() for c in _cols], np.float32)
_bot = cv2.GaussianBlur(_bot.reshape(1, -1), (0, 0), 6).ravel()
_yb = np.interp(np.arange(Wb), _cols, _bot)
_hy = np.arange(Hb)[:, None]
hw[..., 3] = (hw[..., 3] * np.clip((_yb[None, :] - 10 - _hy) / 6, 0, 1)).astype(np.uint8)
Image.fromarray(hw, 'RGBA').save('head.png'); Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), 'RGBA').save('body.png')
ha = hw[..., 3:4].astype(np.float32) / 255
fig = b.copy(); fig[..., :3] = hw[..., :3] * ha + b[..., :3] * (1 - ha); fig[..., 3] = np.maximum(b[..., 3], hw[..., 3])
Image.fromarray(np.clip(fig, 0, 255).astype(np.uint8), 'RGBA').save('figure.png')
print('head scale', round(float(s), 3))
