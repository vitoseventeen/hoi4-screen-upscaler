"""Regenerate HOI4 bitmap fonts at factor F from TrueType, matching original style (size, weight, gradient, shadow)."""
import os, re, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from fontTools.ttLib import TTFont
from common import vfs
from ddsio import read_any, write_any

TTF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ttf') + '/'
WIN = os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts') + '/'
UBU = [TTF + 'Ubuntu-Light.ttf', TTF + 'Ubuntu-Regular.ttf', TTF + 'Ubuntu-Medium.ttf', TTF + 'Ubuntu-Bold.ttf']
# free (OFL) replacements, used for public builds (CRISP_FREE_FONTS=1) or when a Windows/Office font is missing.
# 'path#700' = variable font at that wght axis value
FREE = {
    'times': [TTF + 'Tinos-Regular.ttf', TTF + 'Tinos-Bold.ttf'],
    'sans': [TTF + 'PT_Sans-Web-Regular.ttf', TTF + 'PT_Sans-Web-Bold.ttf'],
    'gothic': [TTF + 'DidactGothic-Regular.ttf', TTF + 'Jost[wght].ttf#500', TTF + 'Jost[wght].ttf#600'],
    'garamond': [TTF + 'EBGaramond[wght].ttf#400', TTF + 'EBGaramond[wght].ttf#700'],
}
WINF = {
    'times': [WIN + 'times.ttf', WIN + 'timesbd.ttf'],
    'arial': [WIN + 'arial.ttf', WIN + 'arialbd.ttf'],
    'tahoma': [WIN + 'tahoma.ttf', WIN + 'tahomabd.ttf'],
    'gothic': [WIN + 'GOTHIC.TTF', WIN + 'GOTHICB.TTF'],
    'garamond': [WIN + 'GARA.TTF', WIN + 'GARABD.TTF'],
}


def _pick(win_key, free_key):
    lst = WINF[win_key]
    if os.environ.get('CRISP_FREE_FONTS') == '1' or not all(os.path.exists(p) for p in lst):
        return FREE[free_key]
    return lst


FACES = {
    'ubuntu': UBU, 'ubuntu light': UBU, '': UBU,
    'times new roman': _pick('times', 'times'),
    'arial': _pick('arial', 'sans'),
    'tahoma': _pick('tahoma', 'sans'),
    'century gothic': _pick('gothic', 'gothic'),
    'garamond': _pick('garamond', 'garamond'),
    'adobe garamond pro': _pick('garamond', 'garamond'),
    'garamond premr pro': _pick('garamond', 'garamond'),
}


def load_font(spec, size):
    path, _, w = spec.partition('#')
    f = ImageFont.truetype(path, float(size))
    if w:
        try:
            f.set_variation_by_axes([float(w)])
        except Exception:
            pass
    return f


WEIGHT_SHIFT = -1
_custom = []
_BASE_FACES = dict(FACES)


def configure(mode='crisp', custom=None, replace_all=False):
    """mode: 'crisp' (lighter, sharp - default), 'hoi4' (weight matched to the original game),
    'custom' (custom = list of .ttf/.otf paths ordered light -> bold; replaces the main Ubuntu font,
    or every face when replace_all=True)."""
    global WEIGHT_SHIFT, _custom, FACES
    FACES = dict(_BASE_FACES)
    _custom = []
    WEIGHT_SHIFT = 0 if mode == 'hoi4' else -1
    if mode == 'custom' and custom:
        _custom = list(custom)
        for k in list(FACES):
            if k in ('ubuntu', 'ubuntu light', '') or replace_all:
                FACES[k] = _custom
        if len(_custom) == 1:
            WEIGHT_SHIFT = 0


# environment overrides (used by CHANGE_FONT.bat / CLI)
if os.environ.get('CRISP_FONT'):
    configure('custom', [p.strip() for p in os.environ['CRISP_FONT'].split(';') if p.strip()],
              os.environ.get('CRISP_FONT_ALL') == '1')
elif os.environ.get('CRISP_FONT_MODE') == 'hoi4':
    configure('hoi4')
SKIP = {'hoi_mapfont4'}  # drawn in map/world space
SAMPLE = 'ABCDEHKMNOPRSTWabdeghkmnoprstwАБВДЕЖИКЛМНОПРСТЯабвдежиклмнопрстя0123456789'

_cmaps = {}


def cmap(path):
    if path not in _cmaps:
        _cmaps[path] = set(TTFont(path.partition('#')[0], lazy=True).getBestCmap().keys())
    return _cmaps[path]


def parse_fnt(path):
    lines = open(path, encoding='utf-8-sig', errors='replace').read().splitlines()
    info = common = None
    chars = []
    kern = []
    for ln in lines:
        kv = dict(re.findall(r'(\w+)=("[^"]*"|\S+)', ln))
        if ln.startswith('info '):
            info = ln
        elif ln.startswith('common '):
            common = {k: int(v) if re.match(r'^-?\d+$', v) else v for k, v in kv.items()}
        elif ln.startswith('char '):
            chars.append({k: int(v) for k, v in kv.items() if re.match(r'^-?\d+$', v)})
        elif ln.startswith('kerning '):
            kern.append({k: int(v) for k, v in kv.items()})
    return info, common, chars, kern


def cell(atlas, c):
    return atlas[c['y']:c['y'] + c['height'], c['x']:c['x'] + c['width']]


def render_mask(font, ch, w, h, px, py):
    im = Image.new('L', (w, h), 0)
    ImageDraw.Draw(im).text((px, py), ch, font=font, fill=255, anchor='ls')
    return np.asarray(im, dtype=np.float32) / 255.0


def core_of(rgba, light):
    a = rgba[..., 3] / 255.0
    if light is None:
        return a
    lum = rgba[..., :3].mean(-1) / 255.0
    return a * np.clip((lum - 0.35) / 0.3, 0, 1)


def fit(atlas, common, chars, candidates):
    base = common['base']
    by = {c['id']: c for c in chars}
    samp = [by[ord(ch)] for ch in SAMPLE if ord(ch) in by and by[ord(ch)]['width'] > 2]
    if len(samp) < 8:
        return None
    # decide whether the fill is light with dark effects
    allpx = np.concatenate([cell(atlas, c).reshape(-1, 4) for c in samp])
    op = allpx[allpx[:, 3] > 200]
    rgb_const = allpx[:, :3].min() > 250
    lum_op = allpx[allpx[:, 3] > 128][:, :3].mean(-1) / 255.0
    dark_frac = float((lum_op < 0.35).mean()) if len(lum_op) else 0.0
    has_effect = (not rgb_const) and dark_frac > 0.12
    light = True if has_effect and (op[:, :3].mean() / 255.0 > 0.45 if len(op) else True) else None
    origs = [core_of(cell(atlas, c).astype(np.float32), light) for c in samp]
    best = None
    for path in candidates:
        cm = cmap(path)
        if not all(c['id'] in cm for c in samp):
            continue
        for coarse in (True, False):
            if coarse:
                sizes = np.arange(6, 90, 0.5)
            else:
                s0 = best[1]
                sizes = np.arange(s0 - 0.5, s0 + 0.55, 0.1)
                if best[0] != path:
                    continue
            for s in sizes:
                font = load_font(path, s)
                inter = uni = 0.0
                for c, o in zip(samp, origs):
                    m = render_mask(font, chr(c['id']), c['width'], c['height'], -c['xoffset'], base - c['yoffset'])
                    inter += np.minimum(m, o).sum()
                    uni += np.maximum(m, o).sum()
                sc = inter / max(uni, 1e-6)
                if best is None or sc > best[2]:
                    best = (path, float(s), sc)
            if coarse and best[0] != path:
                break
    if best is None:
        return None
    path, size, score = best
    font = load_font(path, size)
    # colour profile and effect fit
    lh = common['lineHeight']
    H = max(lh, max(c['yoffset'] + c['height'] for c in chars)) + 4
    prof = np.zeros((H, 3))
    cnt = np.zeros(H)
    effects = []
    for c in samp:
        rgba = cell(atlas, c).astype(np.float32)
        m = render_mask(font, chr(c['id']), c['width'], c['height'], -c['xoffset'], base - c['yoffset'])
        sel = (m > 0.85) & (rgba[..., 3] > 200)
        for r in range(rgba.shape[0]):
            row = c['yoffset'] + r
            if 0 <= row < H and sel[r].any():
                prof[row] += rgba[r][sel[r], :3].sum(0)
                cnt[row] += sel[r].sum()
        effects.append((m, rgba))
    if cnt.sum() == 0:
        return None
    rows = np.where(cnt > 0)[0]
    prof_v = prof[rows] / cnt[rows, None]
    full = np.stack([np.interp(np.arange(H), rows, prof_v[:, k]) for k in range(3)], -1)
    # shadow fit
    resid = []
    for m, rgba in effects:
        a = rgba[..., 3] / 255.0
        resid.append(np.clip(a - m, 0, 1))
    rsum = sum(r.sum() for r in resid)
    msum = sum(m.sum() for m, _ in effects)
    eff = None
    if light and rsum > 0.15 * msum:
        sh_px = np.concatenate([rgba.reshape(-1, 4)[(r.reshape(-1) > 0.4)] for (m, rgba), r in zip(effects, resid)])
        shadow_rgb = sh_px[:, :3].mean(0) if len(sh_px) else np.zeros(3)
        bestE = None
        sub = effects[::max(1, len(effects) // 30)]
        for dil in (0, 0.7, 1, 1.5):
            for dx in (0, 0.5, 1):
                for dy in (0, 0.5, 1, 1.5):
                    for sig in (0, 0.5, 0.8, 1.2):
                        base_e = [(m, effect_alpha(m, dil, dx, dy, sig, 1.0), rgba[..., 3] / 255.0) for m, rgba in sub]
                        for gain in (1, 1.5, 2, 3):
                            num = den = 0.0
                            cache = []
                            for m, e0, t in base_e:
                                e = np.clip(e0 * gain, 0, 1)
                                cov = e * (1 - m)
                                num += (cov * (t - m)).sum()
                                den += (cov * cov).sum()
                                cache.append((m, e, t))
                            opa = float(np.clip(num / max(den, 1e-6), 0, 1))
                            err = sum((((m + opa * e * (1 - m)) - t) ** 2).sum() for m, e, t in cache)
                            if bestE is None or err < bestE[0]:
                                bestE = (err, dil, dx, dy, sig, opa, gain)
        eff = dict(dil=bestE[1], dx=bestE[2], dy=bestE[3], sig=bestE[4], op=bestE[5], gain=bestE[6], rgb=shadow_rgb.tolist())
    return dict(path=path, size=size, score=score, profile=full.tolist(), effect=eff)


def effect_alpha(m, dil, dx, dy, sig, gain=1.0):
    e = m
    if dil > 0:
        e = ndimage.grey_dilation(e, footprint=disk(dil))
    if dx or dy:
        e = ndimage.shift(e, (dy, dx), order=1, mode='constant')
    if sig > 0:
        e = ndimage.gaussian_filter(e, sig)
    return np.clip(e * gain, 0, 1)


def disk(r):
    r = max(r, 0.5)
    R = int(np.ceil(r))
    y, x = np.mgrid[-R:R + 1, -R:R + 1]
    return (x * x + y * y) <= r * r + 0.25


def gen_glyph(font, ch, F, style, base_new):
    """Render glyph at high res; return (rgba array, xoffset, yoffset)."""
    size = font.size
    pad = int(np.ceil(size * 0.6)) + 8
    W = int(size * 2.2) + 2 * pad
    Hh = int(size * 2.2) + 2 * pad
    px, py = pad, pad + int(size * 1.3)
    m = render_mask(font, ch, W, Hh, px, py)
    eff = style['effect']
    if eff:
        e = effect_alpha(m, eff['dil'] * F, eff['dx'] * F, eff['dy'] * F, eff['sig'] * F, eff['gain'])
        e = e * eff['op']
        a = m + e * (1 - m)
    else:
        e = np.zeros_like(m)
        a = m
    ys, xs = np.where(a > 1 / 255)
    if len(xs) == 0:
        return None, 0, 0
    l, t, r, b = xs.min() - 1, ys.min() - 1, xs.max() + 2, ys.max() + 2
    prof = np.asarray(style['profile'])
    # row in original line units: (line_row_hi)/F where line_row_hi = row - py + base_new
    rows = (np.arange(Hh) - py + base_new) / F
    fill = np.stack([np.interp(rows, np.arange(len(prof)), prof[:, k]) for k in range(3)], -1)[:, None, :]
    shadow = np.asarray(eff['rgb'] if eff else [0, 0, 0])[None, None, :]
    se = e * (1 - m)
    with np.errstate(invalid='ignore', divide='ignore'):
        rgb = (fill * m[..., None] + shadow * se[..., None]) / np.maximum(a[..., None], 1e-6)
    out = np.concatenate([np.clip(rgb, 0, 255), (a * 255)[..., None]], -1)
    out = np.round(out[t:b, l:r]).astype(np.uint8)
    return out, l - px, t - py + base_new


def upscale_cell(atlas, c, F):
    sub = cell(atlas, c)
    if sub.size == 0:
        return None, 0, 0
    im = Image.fromarray(sub, 'RGBA').convert('RGBa')
    nw, nh = max(1, round(c['width'] * F)), max(1, round(c['height'] * F))
    out = np.asarray(im.resize((nw, nh), Image.LANCZOS).convert('RGBA'))
    return out, round(c['xoffset'] * F), round(c['yoffset'] * F)


def pack(glyphs, width):
    x = y = rowh = 0
    pos = {}
    for gid, g in sorted(glyphs.items(), key=lambda kv: -(kv[1][0].shape[0] if kv[1][0] is not None else 0)):
        img = g[0]
        if img is None:
            pos[gid] = (0, 0)
            continue
        h, w = img.shape[:2]
        if x + w + 1 > width:
            x = 0
            y += rowh + 1
            rowh = 0
        pos[gid] = (x, y)
        x += w + 1
        rowh = max(rowh, h)
    H = y + rowh + 1
    H = (H + 3) // 4 * 4
    atlas = np.zeros((H, width, 4), np.uint8)
    for gid, g in glyphs.items():
        img = g[0]
        if img is None:
            continue
        x0, y0 = pos[gid]
        atlas[y0:y0 + img.shape[0], x0:x0 + img.shape[1]] = img
    return atlas, pos


FIT_CACHE_FILE = None  # the app points this at a file so the next start is fast as well
_FIT_CACHE = None


def cached_fit(ab, atlas, common, chars, candidates):
    """fit() takes seconds per font and depends only on the original font and the candidate TTFs."""
    global _FIT_CACHE
    if _FIT_CACHE is None:
        try:
            _FIT_CACHE = json.load(open(FIT_CACHE_FILE, encoding='utf-8')) if FIT_CACHE_FILE else {}
        except Exception:
            _FIT_CACHE = {}
    st = os.stat(ab)
    key = json.dumps([os.path.normcase(ab), st.st_size, int(st.st_mtime), list(candidates)])
    if key not in _FIT_CACHE:
        style = fit(atlas, common, chars, candidates)
        _FIT_CACHE[key] = json.loads(json.dumps(style, default=lambda o: o.item() if hasattr(o, 'item') else str(o)))
        if FIT_CACHE_FILE:
            try:
                os.makedirs(os.path.dirname(FIT_CACHE_FILE), exist_ok=True)
                json.dump(_FIT_CACHE, open(FIT_CACHE_FILE, 'w', encoding='utf-8'))
            except Exception:
                pass
    style = _FIT_CACHE[key]
    return json.loads(json.dumps(style)) if style else None  # callers change the dict


def process(rel, ab, F, mod, report):
    name = os.path.splitext(os.path.basename(rel))[0]
    stem = ab[:-4]
    tex_exts = [e for e in ('.dds', '.tga') if os.path.exists(stem + e)]
    if not tex_exts:
        report[rel] = 'no texture'
        return
    info, common, chars, kern = parse_fnt(ab)
    atlas, _ = read_any(stem + tex_exts[0])
    atlas = np.asarray(atlas)
    face = (re.search(r'face="([^"]*)"', info or '') or [None, ''])[1].lower()
    style = None
    if face in FACES and len(rel.replace(chr(92), '/').split('/')) == 3:  # CJK subfolder fonts: upscale only
        style = cached_fit(ab, atlas, common, chars, FACES[face])
    min_score = 0.25 if _custom else (0.45 if os.environ.get('CRISP_FREE_FONTS') == '1' or style and '/ttf/' in style['path'].replace(os.sep, '/') and 'Ubuntu' not in style['path'] else 0.55)
    use_ttf = style is not None and style['score'] > min_score  # substitute fonts look a bit different -> lower bar
    if use_ttf and WEIGHT_SHIFT:
        # fitting against blurry low-res bitmaps biases towards heavier weights; crisp text needs a lighter one
        lst = FACES[face]
        idx = lst.index(style['path'])
        new_idx = min(max(idx + WEIGHT_SHIFT, 0), len(lst) - 1)
        style['fitted_path'] = style['path']
        style['path'] = lst[new_idx]
    font = load_font(style['path'], style['size'] * F) if use_ttf else None
    cm = cmap(style['path']) if use_ttf else set()
    base_new = round(common['base'] * F)
    glyphs = {}
    nttf = 0
    for c in chars:
        valid = 0 <= c['id'] < 0x110000  # some mods have a BMFont fallback glyph with id=-1
        ch = chr(c['id']) if valid else ''
        adv = round(c['xadvance'] * F)
        if use_ttf and valid and c['id'] in cm and c['id'] > 32 and c['width'] > 0:
            img, xo, yo = gen_glyph(font, ch, F, style, base_new)
            nttf += 1
            # natural TTF spacing, but never wider than the original layout expects
            adv = min(adv, max(1, round(font.getlength(ch))))
        elif c['width'] > 0 and c['height'] > 0:
            img, xo, yo = upscale_cell(atlas, c, F)
        else:
            img, xo, yo = None, 0, 0
        glyphs[c['id']] = (img, xo, yo, adv)
    maxw = max((g[0].shape[1] for g in glyphs.values() if g[0] is not None), default=8)
    total = sum(g[0].shape[0] * g[0].shape[1] for g in glyphs.values() if g[0] is not None)
    width = 256
    while width < 4096 and (width * width < total * 1.6 or width < maxw + 2):
        width *= 2
    new_atlas, pos = pack(glyphs, width)
    H, Wd = new_atlas.shape[:2]
    out = []
    info_new = re.sub(r'size=-?\d+', lambda m: 'size=%d' % round(int(m.group(0)[5:]) * F), info) if info else 'info face="" size=0'
    out.append(info_new)
    out.append('common lineHeight=%d base=%d scaleW=%d scaleH=%d pages=1 packed=0 alphaChnl=1 redChnl=0 greenChnl=0 blueChnl=0'
               % (round(common['lineHeight'] * F), base_new, Wd, H))
    out.append('page id=0 file="%s%s"' % (name, tex_exts[0]))
    out.append('chars count=%d' % len(chars))
    for c in chars:
        img, xo, yo, adv = glyphs[c['id']]
        x0, y0 = pos[c['id']]
        w, h = (img.shape[1], img.shape[0]) if img is not None else (0, 0)
        out.append('char id=%-4d x=%-5d y=%-5d width=%-5d height=%-5d xoffset=%-5d yoffset=%-5d xadvance=%-5d page=0  chnl=15'
                   % (c['id'], x0, y0, w, h, xo, yo, adv))
    kk = [(k['first'], k['second'], round(k['amount'] * F)) for k in kern]
    kk = [k for k in kk if k[2] != 0]
    if kk:
        out.append('kernings count=%d' % len(kk))
        for a, b, amt in kk:
            out.append('kerning first=%d  second=%d  amount=%d' % (a, b, amt))
    dst = os.path.join(mod, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
    im = Image.fromarray(new_atlas, 'RGBA')
    for e in tex_exts:
        write_any(os.path.join(mod, os.path.splitext(rel)[0] + e), im)
    report[rel] = dict(ttf=os.path.basename(style['path']) if style else None, size=round(style['size'], 2) if style else None,
                       score=round(style['score'], 3) if style else None, use_ttf=use_ttf, ttf_glyphs=nttf, total=len(chars),
                       effect=bool(style and style['effect']), atlas=(Wd, H))


CJK_LANGS = ('l_simp_chinese', 'l_trad_chinese', 'l_japanese', 'l_korean')


def run(F, mod, only=None, log=print, progress=None, cjk=False):
    """cjk=False skips the chinese/japanese/korean subfolders (several GB, unused unless the game runs in
    one of these languages). With cjk=True they are included but only upscaled, see process()."""
    report = {}
    items = [(rel, ab) for key, (rel, ab) in sorted(vfs('gfx/fonts', ('.fnt',)).items())
             if cjk or len(rel.replace(chr(92), '/').split('/')) == 3]
    for i, (rel, ab) in enumerate(items):
        name = os.path.splitext(os.path.basename(rel))[0]
        if any(name.startswith(k) for k in SKIP) or (only and name not in only):
            continue
        try:
            process(rel, ab, F, mod, report)
        except Exception as ex:
            import traceback
            traceback.print_exc()
            report[rel] = 'ERROR ' + str(ex)
        log('  font %d/%d %s' % (i + 1, len(items), name))
        if progress:
            progress((i + 1) / len(items))
    return report


if __name__ == '__main__':
    rep = run(float(sys.argv[1]), sys.argv[2], sys.argv[3:] or None)
    json.dump(rep, open('font_report.json', 'w'), indent=1, ensure_ascii=False,
              default=lambda o: o.item() if hasattr(o, 'item') else str(o))
