"""Two round box stickers (die-cut with a 1.5 mm white border):
  1) Kami box seal, 50 mm: sage gradient, cream centre with the Arabic logo, arc text «مطبوع بحب» + KAMI PRINTING · BAHRAIN
  2) «صنع في البحرين» / MADE IN BAHRAIN, 45 mm: white, red ring with the flag's serrated edge, red centre text.
Writes stickers.html (one <svg> per sticker, sizes in mm). Render: node brand/stickers/box-stickers/render.js"""
import os, re, math
H = os.path.dirname(os.path.abspath(__file__))
logo = open(os.path.join(H, '../../shop-boards/src/logo_ink.svg')).read()
logo_inner = re.search(r'<svg[^>]*>(.*)</svg>', logo, re.S).group(1)
STAR = 'M50,0 C54,38 62,46 100,50 C62,54 54,62 50,100 C46,62 38,54 0,50 C38,46 46,38 50,0Z'

def kami(D=50.0):
    R = D/2; b = 1.5; r = R - b
    c = R
    star = lambda x, y, s, col: f'<path d="{STAR}" fill="{col}" transform="translate({x-s/2},{y-s/2}) scale({s/100})"/>'
    lw = 24.0; lh = lw * 1035/2080
    return f'''<svg id="kami" overflow="hidden" xmlns="http://www.w3.org/2000/svg" width="{D}mm" height="{D}mm" viewBox="0 0 {D} {D}">
<defs><linearGradient id="sg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#B2BF9D"/><stop offset="1" stop-color="#9CAB86"/></linearGradient>
<path id="topArc" d="M {c-r+5.4},{c} A {r-5.4},{r-5.4} 0 0 1 {c+r-5.4},{c}"/>
<path id="botArc" d="M {c-r+3.2},{c} A {r-3.2},{r-3.2} 0 0 0 {c+r-3.2},{c}"/></defs>
<circle cx="{c}" cy="{c}" r="{R}" fill="#ffffff"/>
<circle cx="{c}" cy="{c}" r="{r}" fill="url(#sg)"/>
<circle cx="{c}" cy="{c}" r="{r-1.3}" fill="none" stroke="#EDE9E0" stroke-width="0.35" stroke-dasharray="0.01 0.9" stroke-linecap="round"/>
<circle cx="{c}" cy="{c}" r="{r-7.2}" fill="#EDE9E0"/>
<circle cx="{c}" cy="{c}" r="{r-8.2}" fill="none" stroke="#9CAB86" stroke-width="0.25"/>
<g transform="translate({c-lw/2},{c-lh/2-0.6}) scale({lw/2080})">{logo_inner}</g>
<text font-family="Readex Pro" font-weight="700" font-size="3.9" fill="#2E3B2A" text-anchor="middle" direction="rtl"><textPath href="#topArc" startOffset="50%">مطبوع بحب</textPath></text>
<text font-family="IBM Plex Sans" font-weight="700" font-size="2.25" letter-spacing="0.55" fill="#EDE9E0" text-anchor="middle"><textPath href="#botArc" startOffset="50%">KAMI PRINTING · BAHRAIN</textPath></text>
{star(c-r+3.6, c, 3.0, '#EDE9E0')}{star(c+r-3.6, c, 3.0, '#E2CDCC')}
</svg>'''

def bahrain(D=45.0, red='#CE1126'):
    R = D/2; b = 1.5; r = R - b; c = R
    ring = 6.4                      # red band width
    rin = r - ring                  # inner edge radius (tips of the teeth point inward)
    n = 24; tooth = 2.3
    pts = []
    for i in range(2*n):
        a = math.pi*2*i/(2*n) - math.pi/2
        rr = rin + (0 if i % 2 == 0 else tooth)        # valleys at rin+tooth, tips at rin
        rr = rin + tooth if i % 2 else rin
        pts.append(f'{c+rr*math.cos(a):.3f},{c+rr*math.sin(a):.3f}')
    serr = 'M' + ' L'.join(pts) + 'Z'
    return f'''<svg id="bahrain" overflow="hidden" xmlns="http://www.w3.org/2000/svg" width="{D}mm" height="{D}mm" viewBox="0 0 {D} {D}">
<defs><path id="enArc" d="M {c-r+2.45},{c} A {r-2.45},{r-2.45} 0 0 1 {c+r-2.45},{c}"/>
<path id="enArc2" d="M {c-r+1.55},{c} A {r-1.55},{r-1.55} 0 0 0 {c+r-1.55},{c}"/></defs>
<circle cx="{c}" cy="{c}" r="{R}" fill="#ffffff"/>
<circle cx="{c}" cy="{c}" r="{r}" fill="{red}"/>
<path d="{serr}" fill="#ffffff"/>
<text font-family="IBM Plex Sans" font-weight="700" font-size="2.6" letter-spacing="0.7" fill="#ffffff" text-anchor="middle"><textPath href="#enArc" startOffset="50%">MADE IN BAHRAIN</textPath></text>
<g fill="#ffffff"><circle cx="{c-r+2.6}" cy="{c+0.0}" r="0.55"/><circle cx="{c+r-2.6}" cy="{c+0.0}" r="0.55"/></g>
<text font-family="IBM Plex Sans" font-weight="700" font-size="2.2" letter-spacing="0.6" fill="#ffffff" text-anchor="middle"><textPath href="#enArc2" startOffset="50%">KAMI PRINTING</textPath></text>
<text x="{c}" y="{c-1.6}" text-anchor="middle" font-family="IBM Plex Sans Arabic" font-weight="700" font-size="5.0" fill="{red}" direction="rtl">صنع في</text>
<text x="{c}" y="{c+5.4}" text-anchor="middle" font-family="IBM Plex Sans Arabic" font-weight="700" font-size="6.6" fill="{red}" direction="rtl">البحرين</text>
</svg>'''

page = f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>Box stickers</title>
<link href="https://fonts.googleapis.com/css2?family=Readex+Pro:wght@700&family=IBM+Plex+Sans:wght@700&family=IBM+Plex+Sans+Arabic:wght@700&display=block" rel="stylesheet">
<style>*{{margin:0;padding:0}}body{{background:transparent}}svg{{display:block;overflow:hidden;margin:8px}}</style></head><body>
{kami()}{bahrain()}</body></html>'''
open(os.path.join(H, 'stickers.html'), 'w', encoding='utf-8').write(page)
print('ok')
