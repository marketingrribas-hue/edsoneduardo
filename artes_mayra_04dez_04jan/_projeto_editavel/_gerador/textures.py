#!/usr/bin/env python3
"""Fundos com efeito: seda ondulada em petróleo, petróleo liso com vinheta, papel marfim com monograma."""
import numpy as np, os, sys
from PIL import Image, ImageFilter

OUT = sys.argv[1]
GR = float(os.environ.get("GRAIN", "0"))
LOGO = sys.argv[2]  # png champagne transparente (original 3600x1040)
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
PET = np.array([0x12, 0x3E, 0x48], float)
MAR = np.array([0xF5, 0xF1, 0xE9], float)


def grain(h, w, amt):
    g = rng.normal(0, 1, (h, w))
    return g[..., None] * amt


def vignette(h, w, strength, cx=.5, cy=.42):
    y, x = np.mgrid[0:h, 0:w]
    d = np.sqrt(((x / w - cx) * 1.0) ** 2 + ((y / h - cy) * (h / w) * .8) ** 2)
    return np.clip(d / .75, 0, 1) ** 1.6 * strength


def save(a, name):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name), optimize=True)


def silk(w, h, seed):
    y, x = np.mgrid[0:h, 0:w].astype(float)
    a = np.deg2rad(-14)
    u = x * np.cos(a) + y * np.sin(a)
    v = -x * np.sin(a) + y * np.cos(a)
    r = np.random.default_rng(seed)
    p = r.uniform(0, 6.28, 4)
    warp = 22 * np.sin(u / 260 + p[0]) + 14 * np.sin(u / 140 + v / 500 + p[1]) + 9 * np.sin(u / 90 + p[2])
    stripes = 0.5 + 0.5 * np.sin(2 * np.pi * (v + warp) / 15.0)
    stripes = stripes ** 6
    # faixas largas de brilho (dobras do tecido)
    fold = 0.5 + 0.5 * np.sin(2 * np.pi * (v + 2.2 * warp) / 520 + p[3])
    fold = fold ** 1.6
    sheen = stripes * (0.25 + 0.75 * fold)
    img = Image.fromarray((sheen * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))
    sheen = np.asarray(img, float) / 255
    # luz suave (canto superior) + sombra nas bordas
    light = np.exp(-(((x - w * .30) / (w * .7)) ** 2 + ((y - h * .30) / (h * .55)) ** 2))
    base = PET[None, None, :] * (0.78 + 0.22 * light[..., None] + 0.10 * fold[..., None])
    hi = np.array([0x2C, 0x6A, 0x77], float)
    col = base + (hi - PET)[None, None, :] * sheen[..., None] * 1.0
    col *= (1 - vignette(h, w, .42))[..., None]
    col += grain(h, w, GR)
    return col


def smooth_pet(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(float)
    light = np.exp(-(((x - w * .5) / (w * .8)) ** 2 + ((y - h * .28) / (h * .6)) ** 2))
    col = PET[None, None, :] * (0.86 + 0.24 * light[..., None])
    col *= (1 - vignette(h, w, .30))[..., None]
    col += grain(h, w, GR)
    return col


def paper(w, h, mono, seed):
    y, x = np.mgrid[0:h, 0:w].astype(float)
    light = np.exp(-(((x - w * .5) / (w * .9)) ** 2 + ((y - h * .4) / (h * .7)) ** 2))
    col = MAR[None, None, :] * (0.955 + 0.045 * light[..., None])
    # monograma gigante em marca d'água, sangrando pela lateral
    m = mono
    s = h * 1.05 / m.height
    mm = m.resize((int(m.width * s), int(m.height * s)), Image.LANCZOS)
    layer = Image.new('L', (w, h), 0)
    ox = int(w * .38) if seed % 2 else int(-mm.width * .35)
    layer.paste(mm.split()[3], (ox, int(h * .02)))
    al = np.asarray(layer, float)[..., None] / 255 * 0.085
    cha = np.array([0xC5, 0xAB, 0x78], float)
    col = col * (1 - al) + cha * al
    col += grain(h, w, GR)
    return col


logo = Image.open(LOGO).convert('RGBA')
mono = logo.crop((180, 130, 880, 896))
for fmt, (w, h) in {'feed': (1080, 1350), 'story': (1080, 1920)}.items():
    save(silk(w, h, 1), f'bg_seda_{fmt}_a.png')
    save(silk(w, h, 5), f'bg_seda_{fmt}_b.png')
    save(smooth_pet(w, h), f'bg_petroleo_{fmt}.png')
    save(paper(w, h, mono, 1), f'bg_marfim_{fmt}_a.png')
    save(paper(w, h, mono, 2), f'bg_marfim_{fmt}_b.png')
print('ok')
