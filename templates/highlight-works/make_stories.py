"""Highlight «أعمالنا»: 9 story slides 1080x1920 with real work photos, Kami style (sage, stars, beige logo)."""
P = '../photos/works/'
slides = [
 ('01-الغلاف', 'أعمالنا', 'شي من شغلنا لعملائنا', None, [P+'dana-shell.jpg', P+'occ-mugs.jpg', P+'school-croc.jpg', P+'grad-flowers.jpg']),
 ('02-المواليد', 'توزيعات المواليد', 'ستيكرات وعلب باسم المولود', P+'baby-sticker.jpg', None),
 ('03-ثيم-المناسبة', 'توزيعات بثيم المناسبة', 'كل التفاصيل بلون الشريطة', P+'dana-shell.jpg', None),
 ('04-الأكواب', 'أكواب مطبوعة', 'بالاسم والرسمة على كل كوب', P+'occ-mugs.jpg', None),
 ('05-التخرج', 'هدايا التخرج', 'كروت للباقات والهدايا', P+'grad-flowers.jpg', None),
 ('06-المدرسة', 'ستيكرات المدرسة', 'بالاسم والصف على ذوق الطفل', P+'school-labels.jpg', None),
 ('07-البراويز', 'براويز ولوحات', 'صوركم بتصميم يليق بمناسبتكم', P+'occ-frame.jpg', None),
 ('08-فوم-بورد', 'لوحات فوم بورد', 'منيو ولوحات للمشاريع والمعارض', '../foam-board/boards-new-bg.jpg', None),
 ('09-اطلبوا', 'عاجبكم شغلنا؟', 'أرسلوا فكرتكم.. والباقي علينا', P+'shell-boxes.jpg', None),
]
css = """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#999;display:flex;flex-wrap:wrap;gap:30px;padding:30px}
.post{flex:none;width:1080px;height:1920px;position:relative;overflow:hidden;color:#2E3B2A;font-family:'IBM Plex Sans Arabic',sans-serif;
 background:linear-gradient(160deg,#B2BF9D 0%,#A9B793 50%,#9CAB86 100%)}
.st{position:absolute;fill:#C9C8B2}.st1{width:220px;height:220px;right:-40px;top:300px;opacity:.9}
.st2{width:640px;height:640px;left:-250px;bottom:260px;fill:#EDE9E0;opacity:.2}
header{position:absolute;top:110px;left:80px;right:80px;display:flex;justify-content:space-between;align-items:center;direction:ltr}
header img{height:84px}
.chip{display:flex;align-items:center;gap:12px;direction:rtl;font-family:'Readex Pro',sans-serif;font-weight:600;font-size:30px}
.chip svg{width:40px;height:40px;fill:none;stroke:#2E3B2A;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.t{position:absolute;left:60px;right:60px;top:255px;text-align:center}
.t h2{font-family:'Readex Pro',sans-serif;font-weight:700;font-size:68px;line-height:1.2}
.t p{margin-top:10px;font-size:34px;font-weight:500;color:#394634}
.frame{position:absolute;left:120px;right:120px;top:450px;height:1104px;border-radius:40px;overflow:hidden;border:12px solid #EDE9E0;background:#EDE9E0;
 box-shadow:0 26px 54px rgba(46,59,42,.22)}
.frame img{width:100%;height:100%;object-fit:cover;display:block}
.frame.land img{object-fit:contain}
.grid{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:12px;width:100%;height:100%}
.grid img{width:100%;height:100%;object-fit:cover;border-radius:22px}
.wa{position:absolute;left:50%;transform:translateX(-50%);top:1615px;display:flex;align-items:center;gap:16px;background:#2E3B2A;color:#EDE9E0;
 border-radius:60px;padding:14px 46px;direction:ltr;white-space:nowrap}
.wa svg{width:52px;height:52px;fill:none;stroke:#EDE9E0;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.wa b{font-family:'Readex Pro',sans-serif;font-size:50px;font-weight:700;letter-spacing:2px}
.wa small{font-size:26px;direction:rtl}
.h{position:absolute;left:0;right:0;top:1735px;text-align:center;font-size:28px;color:#2E3B2A;opacity:.85}
"""
defs = """<svg width="0" height="0" style="position:absolute"><defs>
<symbol id="star" viewBox="0 0 40 40"><path d="M20 0C21 13 27 19 40 20C27 21 21 27 20 40C19 27 13 21 0 20C13 19 19 13 20 0Z"/></symbol>
<symbol id="gal" viewBox="0 0 24 24"><path d="M6.5 5.2h12.3a1.4 1.4 0 0 1 1.4 1.4v9.4"/><rect x="3.6" y="7.6" width="14.2" height="11.6" rx="1.6"/><circle cx="8" cy="11.4" r="1.25"/><path d="M3.8 17.2l4.2-3.9 3 2.6 2.3-2 4.3 3.7"/></symbol>
<symbol id="wa" viewBox="0 0 24 24"><path d="M3.5 20.5l1.3-4A8.5 8.5 0 1 1 8 19.6z"/><path d="M9 8.8c.3 2.8 2.6 5.4 6 6.2l1.2-1.6-2-1-1 .8c-1-.5-2-1.5-2.4-2.4l.8-1-1-2z"/></symbol>
</defs></svg>"""
out = ['<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>Kami Highlight Works</title>',
 '<link href="https://fonts.googleapis.com/css2?family=Readex+Pro:wght@600;700&family=IBM+Plex+Sans+Arabic:wght@400;500;600&display=swap" rel="stylesheet">',
 '<style>'+css+'</style></head><body>'+defs]
for sid, title, sub, img, grid in slides:
    if grid:
        inner = '<div class="grid">' + ''.join(f'<img src="{g}">' for g in grid) + '</div>'; cls = 'frame'
    else:
        inner = f'<img src="{img}">'; cls = 'frame land' if 'boards' in img else 'frame'
    out.append(f'''<section class="post" id="{sid}"><svg class="st st1"><use href="#star"/></svg><svg class="st st2"><use href="#star"/></svg>
<header><img src="../../brand/logo-en-cream.png"><div class="chip"><svg><use href="#gal"/></svg><span>أعمالنا</span></div></header>
<div class="t"><h2>{title}</h2><p>{sub}</p></div>
<div class="{cls}">{inner}</div>
<div class="wa"><svg><use href="#wa"/></svg><small>للطلب واتساب</small><b>66606959</b></div>
<div class="h" dir="ltr">@kami.printing</div></section>''')
out.append('</body></html>')
open('stories.html', 'w', encoding='utf-8').write('\n'.join(out))
print('ok', len(slides))
