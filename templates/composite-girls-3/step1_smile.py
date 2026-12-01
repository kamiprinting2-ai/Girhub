"""Step 1: make the left girl in scene.jpg smile, using her own smiling face from smile.jpg (same child).
Similarity warp on 478 face landmarks -> colour match (LAB mean/std inside the face) -> feathered blend.
Hairline/fringe, ears, earrings and neck stay from the scene."""
import numpy as np, cv2
sc = cv2.imread('scene.jpg'); sm = cv2.imread('smile.jpg')
ps = np.load('smile_lm.npy')[0].astype(np.float32); pd = np.load('scene_lm.npy')[0].astype(np.float32)
M, _ = cv2.estimateAffinePartial2D(ps, pd, method=cv2.LMEDS)
warp = cv2.warpAffine(sm, M, (sc.shape[1], sc.shape[0]), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
pw = cv2.transform(ps[None], M)[0]
def hull_mask(p):
    m = np.zeros(sc.shape[:2], np.uint8); cv2.fillPoly(m, [cv2.convexHull(p.astype(np.int32)).reshape(-1, 2)], 255); return m
m = cv2.bitwise_and(hull_mask(pw), hull_mask(pd)); print('hull ∩', int((m > 0).sum()))
top = int(pd[[70, 63, 105, 66, 107, 336, 296, 334, 293, 300], 1].min()) - 4
m[:top] = 0; print('below brows', int((m > 0).sum()))
m = cv2.erode(m, np.ones((7, 7), np.uint8)); print('eroded', int((m > 0).sum()))
# colour match the warped face to the scene face (LAB, inside mask)
L1 = cv2.cvtColor(warp, cv2.COLOR_BGR2LAB).astype(np.float32); L2 = cv2.cvtColor(sc, cv2.COLOR_BGR2LAB).astype(np.float32)
k = m > 0
for c in range(3):
    a, b = L1[..., c][k], L2[..., c][k]
    L1[..., c] = (L1[..., c] - a.mean()) * (b.std() / max(a.std(), 1e-3)) * 0.85 + (L1[..., c] - a.mean()) * 0.15 + b.mean()
warp_c = cv2.cvtColor(np.clip(L1, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
# match softness/grain of the scene (phone photo): light blur + noise
warp_c = cv2.GaussianBlur(warp_c, (0, 0), 0.7)
noise = np.random.default_rng(3).normal(0, 2.2, warp_c.shape)
warp_c = np.clip(warp_c.astype(np.float32) + noise, 0, 255)
f = cv2.GaussianBlur(m, (0, 0), 7).astype(np.float32)[..., None] / 255
out = (warp_c * f + sc.astype(np.float32) * (1 - f)).astype(np.uint8)
cv2.imwrite('step1.png', out); cv2.imwrite('mask_face.png', m)
