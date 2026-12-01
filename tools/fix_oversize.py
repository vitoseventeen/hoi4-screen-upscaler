"""GPUs can't load textures wider/taller than 16384 px. Animated frame strips can exceed that after upscaling.

Fix: keep ALL frames (the engine may show a frame by number - dropping frames left the operative event window
without background), shrink the strip until it fits, and give every interface element that uses the sprite a
`scale` that draws it at the intended size again.

usage: python fix_oversize.py <mod_dir>
"""
import os, re, sys, struct
from PIL import Image
from ddsio import read_any, write_any

LIMIT = 16384

BLOCK = re.compile(r'(frameAnimatedSpriteType|spriteType)\s*=\s*\{', re.I)
ELEM = re.compile(r'\b(iconType|buttonType|guiButtonType)\s*=\s*\{', re.I)
BACKGROUND = re.compile(r'\bbackground\s*=\s*\{', re.I)


def dims(p):
    b = open(p, 'rb').read(20)
    h, w = struct.unpack('<II', b[12:20])
    return w, h


def _blocks(text, rx):
    """Full text of every `key = { ... }` block matched by rx (braces balanced, # comments ignored)."""
    nc = re.sub(r'#[^\n]*', lambda m: ' ' * len(m.group()), text)  # same length, comments blanked
    for m in rx.finditer(nc):
        i, depth = m.end(), 1
        while depth and i < len(nc):
            depth += {'{': 1, '}': -1}.get(nc[i], 0)
            i += 1
        yield text[m.start():i], nc[m.start():i]


def _scale_users(mod, sprite, factor, log):
    """Multiply (or add) `scale` on interface elements that draw `sprite`."""
    pat = re.compile(r'(spriteType|quadTextureSprite)\s*=\s*"?%s"?(?=\s|$|\})' % re.escape(sprite), re.I)
    files = {}
    for dp, dn, fn in os.walk(os.path.join(mod, 'interface')):
        for f in fn:
            if f.lower().endswith('.gui'):
                files[os.path.normpath(os.path.join(dp, f))] = None
    have = {os.path.normcase(p) for p in files}  # vfs paths differ in case and slashes from os.walk ones
    try:  # .gui files the build did not change are not in the mod yet
        from common import vfs
        for key, (rel, ab) in vfs('interface', ('.gui',)).items():
            dst = os.path.normpath(os.path.join(mod, rel))
            if os.path.normcase(dst) not in have and sprite.lower() in open(ab, 'rb').read().decode('latin-1').lower():
                files[dst] = ab
    except Exception:
        pass
    n = 0
    for dst, src in files.items():
        text = open(src or dst, 'rb').read().decode('latin-1')
        if sprite.lower() not in text.lower():
            continue
        out = text
        for blk, clean in _blocks(text, ELEM):
            if not pat.search(clean) or 'crisp_bg_' in clean:
                continue
            sm = re.search(r'(\bscale\s*=\s*)(\d+(?:\.\d+)?)', clean, re.I)  # same length as blk
            if sm:
                nb = blk[:sm.start()] + sm.group(1) + ('%.4f' % (float(sm.group(2)) * factor)) + blk[sm.end():]
            else:
                k = blk.find('{') + 1
                nb = blk[:k] + '\n\t\t\tscale = %.4f' % factor + blk[k:]
            out = out.replace(blk, nb, 1)
            n += 1
        # a window `background` has no scale: keep it (the engine animates/drags it) and draw the sprite again
        # on top as an icon at the intended size (EventWindow_Operative: the "spy caught" paper)
        for blk, clean in _blocks(out, BACKGROUND):
            if not pat.search(clean) or 'crisp_bg_' + sprite in out:
                continue
            icon = ('\n\t\ticonType = {\n\t\t\tname = "crisp_bg_%s"\n\t\t\tspriteType = "%s"\n'
                    '\t\t\tposition = { x=0 y=0 }\n\t\t\tscale = %.4f\n\t\t\talwaystransparent = yes\n\t\t}'
                    % (sprite, sprite, factor))
            out = out.replace(blk, blk + icon, 1)
            n += 1
        if out != text:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'wb').write(out.encode('latin-1'))
    log('  %s: scale x%.4f on %d element(s)' % (sprite, factor, n))
    return n


def run(mod, log=print):
    fixed = 0
    for dp, dn, fn in os.walk(os.path.join(mod, 'interface')):
        for f in fn:
            if not f.lower().endswith('.gfx'):
                continue
            text = open(os.path.join(dp, f), 'rb').read().decode('latin-1')
            for block, clean in _blocks(text, BLOCK):
                tf = re.search(r'texturefile\s*=\s*"([^"]+)"', clean, re.I)
                nf = re.search(r'noOfFrames\s*=\s*(\d+)', clean, re.I)
                nm = re.search(r'name\s*=\s*"([^"]+)"', clean, re.I)
                if not tf or not nf or not nm:
                    continue
                rel = re.sub(r'/+', '/', tf.group(1).replace('\\', '/'))
                tp = os.path.join(mod, rel)
                if not os.path.exists(tp) or not tp.lower().endswith('.dds'):
                    continue
                w, h = dims(tp)
                n = int(nf.group(1))
                if w <= LIMIT or n < 2:
                    continue
                fw = w // n
                nfw = LIMIT // n  # widest frame that still fits all n frames
                nh = max(1, round(h * nfw / fw))
                im = read_any(tp)[0].convert('RGBa').resize((nfw * n, nh), Image.LANCZOS).convert('RGBA')
                write_any(tp, im)
                _scale_users(mod, nm.group(1), fw / nfw, log)
                fixed += 1
                log('fixed %s: all %d frames kept, width %d -> %d' % (rel, n, w, nfw * n))
    log('oversize strips fixed: %d' % fixed)
    return fixed


if __name__ == '__main__':
    run(sys.argv[1])
