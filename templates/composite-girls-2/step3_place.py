"""Step 3: place figure.png (new child in the gold dress) as a 4th child on the far left of step1.png,
standing a step behind the left girl. Colour match (face to the scene girls' faces, dress to the same dress in the scene),
softness + grain, contact shadow, overlap shading, scene girls kept in front."""
import numpy as np, cv2
from PIL import Image, ImageFilter, ImageChops
SC = Image.open('step1.png').convert('RGB'); W, H = SC.size
fig = Image.open('figure.png').convert('RGBA')
front = Image.open('scene-girls-mask.png').convert('L')
lt = np.load('toddler_lm.npy')[0]; ls = np.load('smile_lm.npy')[0]
s_head = 0.93 * np.linalg.norm(ls[33] - ls[263]) / np.linalg.norm(lt[33] - lt[263])
chin = lt[152]; tc = np.array([ls[152][0] - 6, ls[152][1] + 2])
toF = lambda p: tc + s_head * (p - chin)                       # toddler px -> figure px
fe = toF(lt[[33, 263, 13]])                                      # eyes + mouth in figure coords
fx0, fy0 = fe[:, 0].min() - 20, fe[:, 1].min() - 25; fx1, fy1 = fe[:, 0].max() + 20, fe[:, 1].max() + 30
def lab(img): return np.array(img.convert('LAB')).astype(float)
src = np.concatenate([lab(fig.convert('RGB').crop((int(fx0), int(fy0), int(fx1), int(fy1)))).reshape(-1, 3),
                      lab(fig.convert('RGB').crop((430, 1290, 540, 1480))).reshape(-1, 3)])
dst = np.concatenate([lab(SC.crop((590, 740, 720, 890))).reshape(-1, 3),        # left girl face (scene light)
                      lab(SC.crop((600, 1040, 700, 1160))).reshape(-1, 3)])      # same dress in the scene
ms, ss, md, sd = src.mean(0), src.std(0), dst.mean(0), dst.std(0)
L = lab(fig.convert('RGB')); k = np.clip(sd / ss, 0.8, 1.15)
L = (L - ms) * k * 0.6 + (L - ms) * 0.4 + md
rgb = Image.fromarray(np.clip(L, 0, 255).astype('uint8'), 'LAB').convert('RGB')
scale = 0.66
gw, gh = int(fig.width * scale), int(fig.height * scale)
face_c = fe.mean(0)
fx, fy = 250, 820                                                # face centre target in scene (a bit lower = younger)
ox, oy = int(fx - face_c[0] * scale), int(fy - face_c[1] * scale)
g = rgb.resize((gw, gh), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
n = np.random.default_rng(11).normal(0, 2.4, (gh, gw, 1)) + np.random.default_rng(12).normal(0, 1.1, (gh, gw, 3))
g = Image.fromarray(np.clip(np.array(g).astype(float) + n, 0, 255).astype('uint8')).convert('RGBA')
g.putalpha(fig.split()[3].resize((gw, gh), Image.LANCZOS))
layer = Image.new('RGBA', (W, H)); layer.paste(g, (ox, oy))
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
print('placed', ox, oy, gw, gh)
