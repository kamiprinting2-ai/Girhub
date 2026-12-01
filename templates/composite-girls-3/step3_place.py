"""Step 3 (v2): place the new child (head.png + body.png) on the far left of step1.png.
- head and body colour-matched separately (head -> scene girls' skin/hair, body -> same dress in the scene)
- matched softness: body softened to the head's level, head lightly sharpened; one shared grain pass
- chin shadow on the choker, contact shadow on the sofa, overlap shading under the front girl."""
import numpy as np, cv2
from PIL import Image, ImageFilter, ImageChops
SC = Image.open('step1.png').convert('RGB'); W, H = SC.size
head = Image.open('head.png').convert('RGBA'); body = Image.open('body.png').convert('RGBA')
front = Image.open('scene-girls-mask.png').convert('L')
lt = np.load('toddler_lm.npy')[0]; ls = np.load('smile_lm.npy')[0]
s_head = 0.93 * np.linalg.norm(ls[33] - ls[263]) / np.linalg.norm(lt[33] - lt[263])
chin = lt[152]; tc = np.array([ls[152][0] - 6, ls[152][1] + 2])
_M = np.load('head_M.npy'); toF = lambda p: cv2.transform(np.asarray(p, np.float32).reshape(1, -1, 2), _M)[0].reshape(np.shape(p))
fe = toF(lt[[33, 263, 13, 152]])
def lab(img): return np.array(img.convert('LAB')).astype(np.float32)
def match(img, src_boxes, dst_boxes, amount=1.0):
    s = np.concatenate([lab(img.crop(b)).reshape(-1, 3) for b in src_boxes])
    d = np.concatenate([lab(SC.crop(b)).reshape(-1, 3) for b in dst_boxes])
    L = lab(img); k = np.clip(d.std(0) / s.std(0), 0.8, 1.15)
    L2 = (L - s.mean(0)) * (k * 0.6 + 0.4) + d.mean(0)
    L = L * (1 - amount) + L2 * amount
    return Image.fromarray(np.clip(L, 0, 255).astype('uint8'), 'LAB').convert('RGB')
fx0, fy0 = int(fe[:2, 0].min() - 10), int(fe[:2, 1].min() + 10); fx1, fy1 = int(fe[:2, 0].max() + 10), int(fe[3, 1] - 25)
# ONE colour transform for the whole child (face + dress sampled together, like v1 which looked natural)
fig_rgb = Image.alpha_composite(body, head).convert('RGB')
src = np.concatenate([lab(fig_rgb.crop((fx0, fy0, fx1, fy1))).reshape(-1, 3), lab(fig_rgb.crop((430, 1290, 540, 1480))).reshape(-1, 3)])
dst = np.concatenate([lab(SC.crop((590, 740, 720, 890))).reshape(-1, 3), lab(SC.crop((600, 1040, 700, 1160))).reshape(-1, 3)])
k = np.clip(dst.std(0) / src.std(0), 0.8, 1.15)
def apply(img):
    L = lab(img); L = (L - src.mean(0)) * (k * 0.6 + 0.4) + dst.mean(0)
    return Image.fromarray(np.clip(L, 0, 255).astype('uint8'), 'LAB').convert('RGB')
body_rgb = apply(body.convert('RGB'))
# head: keep her own features/contrast; only a light shift of brightness + white balance toward the scene
_h = head.convert('RGB'); Lh = lab(_h)
hs = lab(_h.crop((fx0, fy0, fx1, fy1))).reshape(-1, 3); hd = lab(SC.crop((590, 740, 720, 890))).reshape(-1, 3)
Lh = Lh + (hd.mean(0) - hs.mean(0)) * np.array([0.35, 0.35, 0.35])
# match the scene's light on the face (QA): -5 brightness, warmer, and the scene's light direction
# (in the photo the cheek on the image-right is ~12 L brighter than the image-left one)
Lh[..., 0] -= 5; Lh[..., 1] += 2.5; Lh[..., 2] += 5
_hx = np.arange(Lh.shape[1])[None, :].astype(np.float32)
_fc = toF(lt[[205, 425]]); _cx = _fc[:, 0].mean(); _span = abs(_fc[1, 0] - _fc[0, 0]) + 1
Lh[..., 0] += np.clip((_hx - _cx) / _span, -1.2, 1.2) * 12
head_rgb = Image.fromarray(np.clip(Lh, 0, 255).astype('uint8'), 'LAB').convert('RGB')
# dress: second pass, whole dress vs the same whole dress worn in the scene (left girl), alpha-weighted
fm = np.array(front)[1000:1449, 470:880] > 200                        # scene left girl, below the choker
sd = lab(SC.crop((470, 1000, 880, 1449)))[fm]
ba = np.array(body.split()[3]); bm = ba > 200; bm[:1000] = False
sb = lab(body_rgb)[bm]
Lb = lab(body_rgb)
d = sd.mean(0) - sb.mean(0)
Lb[..., 0] = np.clip(Lb[..., 0] + d[0] * 1.0, 0, 255)                 # brightness: most of the way
Lb[..., 1:] = Lb[..., 1:] + d[1:] * 1.0                                 # tint: half, no stretch (avoids colour spikes)
body_rgb = Image.fromarray(np.clip(Lb, 0, 255).astype('uint8'), 'LAB').convert('RGB')
print('dress L/a/b src', sb.mean(0).round(1), 'dst', sd.mean(0).round(1))
scale = 0.645
gw, gh = int(body.width * scale), int(body.height * scale)
face_c = fe[:3].mean(0)
fx, fy = 250, 855
ox, oy = int(fx - face_c[0] * scale), int(fy - face_c[1] * scale)
def prep(rgb, a, blur, sharpen):
    im = rgb.resize((gw, gh), Image.LANCZOS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    if sharpen: im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=sharpen, threshold=2))
    im = im.convert('RGBA'); im.putalpha(a.resize((gw, gh), Image.LANCZOS)); return im
# clean dress outline: pull the alpha in ~2 px and give fringe pixels the colour of the nearest solid dress pixel
_ba = np.array(body.split()[3]).astype(np.float32) / 255
_ba = cv2.erode(_ba, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
_ba = cv2.GaussianBlur(_ba, (0, 0), 0.9)
_br = np.array(body_rgb); _solid = (_ba > 0.97).astype(np.uint8)
_, _lab = cv2.distanceTransformWithLabels(1 - _solid, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
_ys, _xs = np.where(_solid > 0); _idx = np.zeros(_lab.max() + 1, np.int64); _idx[_lab[_ys, _xs]] = np.arange(len(_ys))
_near = _idx[_lab]; _e = (_ba > 0.003) & (_ba <= 0.97)
_dec = _br.copy(); _dec[_e] = _br[_ys[_near[_e]], _xs[_near[_e]]]
_w = np.clip((_ba - 0.3) / 0.6, 0, 1)[..., None]                      # real colour where mostly opaque
_br = (_br * _w + _dec * (1 - _w)).astype(np.uint8)
body_rgb = Image.fromarray(_br); body_alpha = Image.fromarray((_ba * 255).astype(np.uint8))
# QA: the dress was ~2.5x sharper and more contrasty than the same dress on the girl next to her -> soften + lower contrast
_Lb2 = lab(body_rgb); _m = _Lb2[..., 0][np.array(body_alpha) > 200].mean(); _Lb2[..., 0] = _m + (_Lb2[..., 0] - _m) * 0.9
body_rgb = Image.fromarray(np.clip(_Lb2, 0, 255).astype('uint8'), 'LAB').convert('RGB')
b_l = prep(body_rgb, body_alpha, 0.57, 0)
h_l = prep(head_rgb, head.split()[3], 0, 70)
# chin shadow: head silhouette shifted down onto the choker/neck, only where body is
ha = np.array(h_l.split()[3]).astype(np.float32)
sh = cv2.GaussianBlur(np.roll(ha, 9, axis=0), (0, 0), 7) * 0.42
sh = sh * (np.array(b_l.split()[3]) / 255.0) * (1 - ha / 255.0)
chin_sh = Image.new('RGBA', (gw, gh), (35, 18, 10, 0)); chin_sh.putalpha(Image.fromarray(sh.clip(0, 255).astype('uint8')))
fig = Image.alpha_composite(Image.alpha_composite(b_l, chin_sh), h_l)
# choker back IN FRONT of the chin (it wraps the neck), with a soft contact shadow of the chin on it
_cm = np.array(Image.open('choker_mask.png').convert('L')).astype(np.float32) / 255
_chin_y = toF(lt[152])[1]                                                  # new chin in body coords
_yy = np.arange(_cm.shape[0])[:, None]
_cm *= np.clip((_yy - (_chin_y - 3)) / 5, 0, 1)                            # chin stays in front of the choker's top edge
_cm = cv2.GaussianBlur(_cm, (0, 0), 1.5)
ch_a = Image.fromarray((_cm * 255).astype(np.uint8))
# choker: its own colour, from the untouched photo, matched to the same choker worn by the girl next to her
_ch_src = np.array(body.convert('RGB')); _cmask = np.array(Image.open('choker_mask.png').convert('L')) > 128
_sc = np.array(SC.crop((520, 860, 760, 1040)).convert('RGB')); _shs = cv2.cvtColor(_sc, cv2.COLOR_RGB2HSV)
_sg = (_shs[..., 0] >= 14) & (_shs[..., 0] <= 34) & (_shs[..., 1] > 120) & (_shs[..., 2] > 120)
_d = cv2.cvtColor(_sc, cv2.COLOR_RGB2LAB)[_sg].astype(np.float32)
_Lc = cv2.cvtColor(_ch_src, cv2.COLOR_RGB2LAB).astype(np.float32); _s = _Lc[_cmask]
_Lc = (_Lc - _s.mean(0)) * np.clip(_d.std(0) / _s.std(0), 0.85, 1.2) + _d.mean(0)
print('choker LAB src', _s.mean(0).round(1), 'dst', _d.mean(0).round(1))
choker_rgb = Image.fromarray(cv2.cvtColor(np.clip(_Lc, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB))
c_l = prep(choker_rgb, ch_a, 0, 60)
cha = np.array(c_l.split()[3]).astype(np.float32) / 255
hav = np.array(h_l.split()[3]).astype(np.float32) / 255
contact = cv2.GaussianBlur(np.roll(hav, 4, axis=0), (0, 0), 3) * cha * 0.35
c_arr = np.array(c_l).astype(np.float32); c_arr[..., :3] *= (1 - contact[..., None])
fig = Image.alpha_composite(fig, Image.fromarray(c_arr.clip(0, 255).astype('uint8'), 'RGBA'))
# one shared grain over the whole child
arr = np.array(fig).astype(np.float32)
rng = np.random.default_rng(11)
noise = rng.normal(0, 2.3, (gh, gw, 1)) + rng.normal(0, 1.0, (gh, gw, 3))
hmask = (np.array(h_l.split()[3]).astype(np.float32) / 255)[..., None]
arr[..., :3] += noise * (1 - 0.55 * hmask)                       # lighter grain on the face
fig = Image.fromarray(arr.clip(0, 255).astype('uint8'), 'RGBA')
layer = Image.new('RGBA', (W, H)); layer.paste(fig, (ox, oy))
sh_a = ImageChops.offset(layer.split()[3].filter(ImageFilter.GaussianBlur(28)), 26, 14).point(lambda v: int(v * 0.38))
shadow = Image.new('RGBA', (W, H), (40, 18, 14, 0)); shadow.putalpha(sh_a)
occ = ImageChops.multiply(front.filter(ImageFilter.GaussianBlur(22)), layer.split()[3]).point(lambda v: int(v * 0.45))
occ_l = Image.new('RGBA', (W, H), (25, 10, 8, 0)); occ_l.putalpha(occ)
front_l = SC.convert('RGBA'); front_l.putalpha(front)
out = SC.convert('RGBA')
for l in (shadow, layer, occ_l, front_l): out = Image.alpha_composite(out, l)
out.convert('RGB').save('final.png')
for nme, l in [('L1-scene-smiling', SC.convert('RGBA')), ('L2-shadow', shadow), ('L3-new-child', layer), ('L4-overlap', occ_l), ('L5-front-girls', front_l)]:
    l.save(f'layer-{nme}.png')
np.save('place.npy', np.array([scale, ox, oy])); print('placed', ox, oy, gw, gh)
