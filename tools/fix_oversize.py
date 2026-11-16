"""GPUs can't load textures wider/taller than 16384 px. Animated frame strips can exceed that after upscaling.
Fix: drop every second frame (keeping the last one) and halve the fps so the animation keeps its duration.

usage: python fix_oversize.py <mod_dir>
"""
import os, re, sys, struct
import numpy as np
from PIL import Image
from ddsio import read_any, write_any

LIMIT = 16384


def dims(p):
    b = open(p, 'rb').read(20)
    h, w = struct.unpack('<II', b[12:20])
    return w, h


BLOCK = re.compile(r'(frameAnimatedSpriteType|spriteType)\s*=\s*\{', re.I)
def run(mod, log=print):
    fixed = 0
    for dp, dn, fn in os.walk(os.path.join(mod, 'interface')):
        for f in fn:
            if not f.lower().endswith('.gfx'):
                continue
            path = os.path.join(dp, f)
            text = open(path, 'rb').read().decode('latin-1')
            out = text
            for m in BLOCK.finditer(text):
                # find matching brace
                i = m.end()
                depth = 1
                while depth and i < len(text):
                    depth += {'{': 1, '}': -1}.get(text[i], 0)
                    i += 1
                block = text[m.start():i]
                tf = re.search(r'texturefile\s*=\s*"([^"]+)"', block, re.I)
                nf = re.search(r'noOfFrames\s*=\s*(\d+)', block, re.I)
                if not tf or not nf:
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
                arr = np.asarray(read_any(tp)[0])
                keep = list(range(n - 1, -1, -2))[::-1]  # every 2nd frame, always including the last
                while len(keep) * fw > LIMIT:
                    keep = keep[1::2] if keep[-1] in keep[1::2] else keep[::2]
                strip = np.concatenate([arr[:, k * fw:(k + 1) * fw] for k in keep], axis=1)
                write_any(tp, Image.fromarray(strip, 'RGBA'))
                nb = re.sub(r'(noOfFrames\s*=\s*)\d+', lambda mm: mm.group(1) + str(len(keep)), block, flags=re.I)
                ratio = len(keep) / n
                nb = re.sub(r'(animation_rate_fps\s*=\s*)(\d+(?:\.\d+)?)',
                            lambda mm: mm.group(1) + str(max(1, round(float(mm.group(2)) * ratio))), nb, flags=re.I)
                out = out.replace(block, nb)
                fixed += 1
                log('fixed ' + rel + ' ' + '%d frames -> %d, width %d -> %d' % (n, len(keep), w, strip.shape[1]))
            if out != text:
                open(path, 'wb').write(out.encode('latin-1'))
    log('oversize strips fixed: %d' % fixed)
    return fixed


if __name__ == '__main__':
    run(sys.argv[1])
