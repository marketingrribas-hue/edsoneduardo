import os, glob, html, sys
from PIL import Image
O = sys.argv[1]; W = sys.argv[2]
TH = os.path.join(W, 'th')
FONTS = '/home/user/edsoneduardo/artes_mayra_04dez_04jan/_projeto_editavel/_assets/fonts.css'
e = lambda t: html.escape(t)
pages = []; txt = []
days = sorted(glob.glob(O + '/20*'))
for d in days:
    name = os.path.basename(d)
    imgs = sorted(glob.glob(d + '/*.png'), key=lambda f: (0 if 'FEED' in f else 1 if 'REEL' in f else 2, f))
    tags = []
    for f in imgs:
        im = Image.open(f).convert('RGB')
        h = 300 if im.height == 1350 else 340
        t = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
        p = os.path.join(TH, name + '_' + os.path.basename(f).replace('.png', '.jpg'))
        t.save(p, quality=86)
        tags.append(f'<figure><img src="file://{p}"><figcaption>{os.path.basename(f)}</figcaption></figure>')
    leg = open(d + '/LEGENDA.txt', encoding='utf-8').read()
    rr = open(d + '/ROTEIRO_REEL.txt', encoding='utf-8').read() if os.path.exists(d + '/ROTEIRO_REEL.txt') else ''
    head = leg.split('\n')[0]
    body = leg.split('\n', 1)[1]
    blocks = e(body).replace('=' * 60 + '\n', '').replace('\n' + '=' * 60, '')
    pages.append(f'''<section><h1>{e(head.replace("MAYRA SOUZA · @mayrafc.souza · ", ""))}</h1>
<div class="grid">{"".join(tags)}</div>
<div class="cols"><pre>{blocks}</pre>{f"<pre class=reel>{e(rr)}</pre>" if rr else ""}</div></section>''')
    txt.append(leg + ('\n' + rr if rr else '') + '\n' + '#' * 70 + '\n')
cover = f'''<section class="cover"><div><p class="k">@mayrafc.souza · Especialista em ICMS</p>
<h1 class="big">Roteiro editorial<br><em>04/12/2026 a 04/01/2027</em></h1>
<p>32 dias · 12 carrosséis · 6 cards únicos · 5 Reels · 3 Stories por dia · 179 artes</p>
<p class="small">Cada página traz as artes do dia, a legenda, o texto e a chamada de apoio de cada Story, os stickers,
o roteiro do Reel (quando houver), as fontes para conferência e os pontos de validação. Pautas técnicas:
a Mayra valida vigência, abrangência e exceções antes de publicar.</p></div></section>'''
doc = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="file://{FONTS}"><style>
@page{{size:A4 landscape;margin:12mm}}
body{{font-family:'DM Sans';color:#123E48;margin:0}}
section{{page-break-after:always;}}
h1{{font-size:20px;margin:0 0 8px;padding-bottom:6px;border-bottom:2px solid #C5AB78}}
.grid{{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px}}
figure{{margin:0;text-align:center}} figure img{{height:118px;display:block;border:1px solid #ddd}}
figcaption{{font-size:7.5px;color:#567}}
.cols{{display:flex;gap:14px}} pre{{flex:1;column-count:2;column-gap:14px;white-space:pre-wrap;font-family:'DM Sans';font-size:8.6px;line-height:1.35;margin:0}}
pre.reel{{flex:.6;column-count:1;background:#F5F1E9;padding:8px}}
.cover{{height:180mm;display:flex;align-items:center;background:#123E48;color:#F5F1E9;padding:0 20mm}}
.cover h1{{border:0;font-family:'Playfair Display';font-weight:400;font-size:44px;line-height:1.15}}
.cover em{{color:#C5AB78}} .cover .k{{letter-spacing:.2em;text-transform:uppercase;font-size:12px;color:#C5AB78}}
.cover p{{font-size:14px}} .cover .small{{font-size:11px;max-width:160mm;opacity:.85}}
</style></head><body>{cover}{"".join(pages)}</body></html>'''
open(os.path.join(W, 'roteiro.html'), 'w', encoding='utf-8').write(doc)
open(os.path.join(O, 'ROTEIRO_COMPLETO.txt'), 'w', encoding='utf-8').write(
    'MAYRA SOUZA · ROTEIRO COMPLETO · 04/12/2026 a 04/01/2027\n' + '#' * 70 + '\n\n' + '\n'.join(txt))
print('ok')
