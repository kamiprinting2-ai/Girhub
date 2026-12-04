"""Erase readable names/text from stock photos (fills with soft paper tone). usage: python3 -I clean_text.py photos_dir"""
import sys, os
from PIL import Image, ImageFilter, ImageDraw
import numpy as np
d = sys.argv[1]
BOXES = {'wedding-1.jpg': [(340, 620, 720, 960), (750, 50, 1060, 600), (60, 1140, 470, 1280)],
         'wedding-2.jpg': [(1500-1080+70, 560, 1500-1080+470, 1200)]}
rng = np.random.default_rng(1)
for f, boxes in BOXES.items():
    p = os.path.join(d, f); im = Image.open(p).convert('RGB')
    for (x0, y0, x1, y1) in boxes:
        reg = im.crop((x0, y0, x1, y1)); a = np.asarray(reg, float)
        tone = np.percentile(a.reshape(-1, 3), 70, axis=0)        # paper colour (ignores dark text)
        base = np.asarray(reg.filter(ImageFilter.GaussianBlur(30)), float)
        fill = base * .35 + tone * .65 + rng.normal(0, 3.5, a.shape)
        m = Image.new('L', reg.size, 0); ImageDraw.Draw(m).rounded_rectangle((6, 6, reg.size[0]-6, reg.size[1]-6), 18, fill=255)
        m = m.filter(ImageFilter.GaussianBlur(6))
        im.paste(Image.composite(Image.fromarray(np.clip(fill, 0, 255).astype(np.uint8)), reg, m), (x0, y0))
    im.save(p, quality=90); print('cleaned', f)
