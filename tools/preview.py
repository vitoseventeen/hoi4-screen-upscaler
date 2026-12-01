"""Preview at real pixel size: a game button and text, rendered like vanilla at UI scale F (stretched, blurry)
and like Crisp UI (texture upscaled once, text re-rendered at the target size)."""
import os
import numpy as np
from PIL import Image, ImageDraw
from fontgen import parse_fnt
from ddsio import read_any

FONTS = ['hoi_18mbs', 'hoi_18mbs_cryllic', 'hoi_16mbs', 'hoi_16mbs_cryllic']
LINES = [('hoi_18mbs', 'Germany 1936  -  National Focus'),
         ('hoi_16mbs', 'Political Power +1.50   Stability 62%')]


class BMFont:
    def __init__(self, paths):
        self.chars, self.kern, self.atlas = {}, {}, []
        self.line = 0
        for i, p in enumerate(paths):
            if not os.path.exists(p):
                continue
            info, common, chars, kern = parse_fnt(p)
            stem = p[:-4]
            tex = stem + ('.dds' if os.path.exists(stem + '.dds') else '.tga')
            self.atlas.append(np.asarray(read_any(tex)[0]).astype(np.float32))
            self.line = max(self.line, common['lineHeight'])
            for c in chars:
                self.chars.setdefault(c['id'], (len(self.atlas) - 1, c))  # first file wins, like the engine
            for k in kern:
                self.kern.setdefault((k['first'], k['second']), k['amount'])

    def draw(self, out, x, y, text):
        prev = None
        for ch in text:
            e = self.chars.get(ord(ch))
            if not e:
                x += self.line // 3
                continue
            a, c = e
            if prev:
                x += self.kern.get((prev, c['id']), 0)
            g = self.atlas[a][c['y']:c['y'] + c['height'], c['x']:c['x'] + c['width']]
            y0, x0 = y + c['yoffset'], x + c['xoffset']
            hh, ww = g.shape[:2]
            if hh and ww and y0 >= 0 and x0 >= 0:
                reg = out[y0:y0 + hh, x0:x0 + ww]
                gg = g[:reg.shape[0], :reg.shape[1]]
                al = gg[..., 3:4] / 255
                reg[:] = reg * (1 - al) + gg[..., :3] * al
            x += c['xadvance']
            prev = c['id']
        return x


def _bg(common, w, h):
    p = common.find_file('gfx/interface/tiles/tiled_window_transparent.dds') or common.find_file('gfx/interface/tiles/tiled_bg.dds')
    base = np.zeros((h, w, 3), np.float32) + (38, 44, 50)
    if p:
        t = np.asarray(read_any(p)[0].convert('RGB')).astype(np.float32)
        cx, cy = t.shape[1] // 2, t.shape[0] // 2
        tile = t[cy - 8:cy + 8, cx - 8:cx + 8]
        if tile.size:
            reps = (h // tile.shape[0] + 1, w // tile.shape[1] + 1, 1)
            base = np.tile(tile, reps)[:h, :w] * 0.8
    return base


BUTTON = ('gfx/interface/button_221x34.dds', 'hoi_18mbs', 'Load Game')

SAMPLES = {  # button, line 1, line 2 - game text in the language of the window (English for the rest)
    'en': ('Load Game', 'Germany 1936  -  National Focus', 'Political Power +1.50   Stability 62%'),
    'ru': ('Загрузить игру', 'Германия 1936  -  Национальный фокус', 'Полит. власть +1.50   Стабильность 62%'),
}


def set_language(lang):
    global BUTTON, LINES
    b, l1, l2 = SAMPLES.get(lang, SAMPLES['en'])
    BUTTON = BUTTON[:2] + (b,)
    LINES = [(LINES[0][0], l1), (LINES[1][0], l2)]


LABELS = {'vanilla': 'Now: game UI scale x%s (blurry)', 'crisp': 'With Crisp UI (sharp)', 'zoom': 'Magnifier x3:'}  # the app replaces these when translated
LABEL_TTF = None  # (bold, regular) font files for the labels when the bundled font lacks the script


def _button(common, crisp_dir, F):
    p = common.find_file(BUTTON[0])
    if not p:
        return []
    tex = read_any(p)[0].convert('RGBA')
    w, h = tex.size
    van = BMFont([common.find_file('gfx/fonts/%s.fnt' % n) or '' for n in (BUTTON[1], BUTTON[1] + '_cryllic')])
    new = BMFont([os.path.join(crisp_dir, 'gfx', 'fonts', n + '.fnt') for n in (BUTTON[1], BUTTON[1] + '_cryllic')])

    def one(t, font, f):
        pad = round(8 * f)
        tw, th = t.size
        bg = _bg(common, tw + 2 * pad, th + 2 * pad)
        im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
        im.alpha_composite(t, (pad, pad))
        a = np.asarray(im.convert('RGB')).astype(np.float32).copy()
        text_w = _measure(font, BUTTON[2])
        font.draw(a, pad + max(0, (tw - text_w) // 2), pad + max(0, (th - font.line) // 2), BUTTON[2])
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    # vanilla: 1x button, then the whole thing stretched by F
    a = one(tex, van, 1)
    a = a.resize((round(a.size[0] * F), round(a.size[1] * F)), Image.BILINEAR)
    # crisp: texture upscaled like the build does, text drawn with the re-rendered font
    big = tex.convert('RGBa').resize((round(w * F), round(h * F)), Image.LANCZOS).convert('RGBA')
    b = one(big, new, F)
    return [(a, b)]


def _measure(font, text):
    x = 0
    for ch in text:
        e = font.chars.get(ord(ch))
        x += e[1]['xadvance'] if e else font.line // 3
    return x


def _text(common, font, F, text, stretch):
    """One text sample on a game background. stretch=True: drawn at 1x and stretched by F (the game's UI scale)."""
    pad = 6
    w = _measure(font, text) + 2 * pad
    h = int(font.line * 1.3) + 4
    a = _bg(common, w, h)
    font.draw(a, pad, 2, text)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return im.resize((round(w * F), round(h * F)), Image.BILINEAR) if stretch else im


def make(common, crisp_dir, F, width=720):
    """Two columns at real pixel size (left: the game at UI scale F, right: Crisp UI) and a 3x magnifier below."""
    from PIL import ImageFont
    pairs = _button(common, crisp_dir, F)
    for name, text in LINES:
        van = BMFont([common.find_file('gfx/fonts/%s.fnt' % n) or '' for n in (name, name + '_cryllic')])
        new = BMFont([os.path.join(crisp_dir, 'gfx', 'fonts', n + '.fnt') for n in (name, name + '_cryllic')])
        pairs.append((_text(common, van, F, text, True), _text(common, new, 1, text, False)))
    ttf = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ttf')
    try:  # bundled font: the PIL default font has no Cyrillic
        bold, regular = LABEL_TTF or (os.path.join(ttf, 'PT_Sans-Web-Bold.ttf'),
                                      os.path.join(ttf, 'PT_Sans-Web-Regular.ttf'))
        hf = ImageFont.truetype(bold, 15)
        sf = ImageFont.truetype(regular, 13)
    except Exception:
        hf = sf = None
    gap, m, head = 6, 8, 24
    colw = (width - 3 * m) // 2
    cols = [(LABELS['vanilla'] % F, (215, 130, 100), [p[0] for p in pairs]),
            (LABELS['crisp'], (130, 210, 130), [p[1] for p in pairs])]
    body = max(sum(im.size[1] + gap for im in ims) for _, _, ims in cols)
    # magnifier: the same word from both columns, 3x, nearest neighbour - shows blur vs sharp edges
    Z = 3
    zw = colw // Z
    zooms = []
    for _, _, ims in cols:
        src = ims[1]  # the first text line
        crop = src.crop((0, 0, min(zw, src.size[0]), src.size[1]))
        zooms.append(crop.resize((crop.size[0] * Z, crop.size[1] * Z), Image.NEAREST))
    zh = max(z.size[1] for z in zooms)
    H = head + body + 22 + zh + m
    img = Image.new('RGB', (width, H), (24, 28, 32))
    d = ImageDraw.Draw(img)
    for i, (title, col, ims) in enumerate(cols):
        x = m + i * (colw + m)
        d.text((x, 4), title, fill=col, font=hf)
        y = head
        for im in ims:
            img.paste(im.crop((0, 0, min(colw, im.size[0]), im.size[1])), (x, y))  # real size, never rescaled
            y += im.size[1] + gap
        img.paste(zooms[i].crop((0, 0, min(colw, zooms[i].size[0]), zh)), (x, head + body + 22))
    d.text((m, head + body + 3), LABELS.get('zoom', 'Magnifier x3:'), fill=(170, 170, 170), font=sf)
    d.line((m, head + body, width - m, head + body), fill=(60, 66, 72))
    return img
