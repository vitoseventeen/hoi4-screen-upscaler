"""Upscale every texture referenced by interface sprites by factor F (frame-aware)."""
import os, re, sys, math, json, time
from multiprocessing import Pool
from PIL import Image
from pdxparse import blocks
from common import vfs, find_file
from ddsio import read_any, write_any

TEX_KEYS = {'texturefile', 'texturefile1', 'texturefile2', 'animationmaskfile', 'masking_texture'}
SKIP_BLOCKS = {'arrowtype'}


def collect():
    frames = {}
    for key, (rel, ab) in vfs('interface', ('.gfx', '.gui')).items():
        text = open(ab, 'rb').read().decode('latin-1')
        groups = {}
        for path, bid, k, v in blocks(text):
            groups.setdefault(bid, (path, {}))[1].setdefault(k.lower(), v.strip('"'))
        for path, d in groups.values():
            if any(p in SKIP_BLOCKS for p in path):
                continue
            try:
                nf = int(float(d.get('noofframes', '1')))
            except ValueError:
                nf = 1
            for k in TEX_KEYS:
                if k in d and re.search(r'\.(dds|tga|png)$', d[k], re.I):
                    t = re.sub(r'/+', '/', d[k].replace('\\', '/'))
                    if t.lower().startswith('gfx/fonts/'):
                        continue
                    n = nf if k == 'texturefile' else 1
                    prev = frames.get(t.lower(), (t, ()))[1]
                    frames[t.lower()] = (t, tuple(sorted(set(prev) | {n})))  # all frame counts using this texture
    return frames


def job(args):
    rel, nf, F, mod = args[:4]
    compress = len(args) > 4 and args[4]
    src = find_file(rel)
    if not src:
        for alt in ('.dds', '.tga', '.png'):
            cand = os.path.splitext(rel)[0] + alt
            src = find_file(cand)
            if src:
                rel = cand
                break
    if not src:
        return ('missing', rel)
    dst = os.path.join(mod, rel)
    if os.path.exists(dst):
        return ('skip', rel)
    try:
        im, mips = read_any(src)
    except Exception as ex:
        return ('error', rel + ' ' + str(ex))
    w, h = im.size
    counts = nf if isinstance(nf, (tuple, list)) else (nf,)
    usable = [n for n in counts if n > 1 and w % n == 0]
    if usable:
        n = max(usable)  # keep frame boundaries exact for the strip that really divides the texture
        nw = max(1, round(w / n * F)) * n
    else:
        nw = max(1, round(w * F))
    nf = max(usable) if usable else 1
    nh = max(1, round(h * F))
    big = compress and dst.lower().endswith('.dds') and nw * nh >= 128 * 128
    if big and nf == 1:
        # block compression wants multiples of 4; a <=2 px change is invisible on large textures
        nw, nh = max(4, round(nw / 4) * 4), max(4, round(nh / 4) * 4)
    out = im.convert('RGBa').resize((nw, nh), Image.LANCZOS).convert('RGBA')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + '.%d.part' % os.getpid() + os.path.splitext(dst)[1]
    if big and nw % 4 == 0 and nh % 4 == 0:
        opaque = out.getchannel('A').getextrema()[0] == 255
        out.save(tmp, format='DDS', pixel_format='DXT1' if opaque else 'DXT5')
    else:
        write_any(tmp, out, mips)
    try:
        os.replace(tmp, dst)
    except OSError:
        # same texture referenced under two names (.tga/.dds) and written by another worker
        if os.path.exists(tmp):
            os.remove(tmp)
        return ('skip', rel)
    return ('ok', rel)


def run(F, mod, dirs=None, compress=False, log=print, progress=None):
    if dirs:
        frames = {}
        for d in dirs:
            for k, (rel, ab) in vfs(d, ('.dds', '.tga', '.png')).items():
                frames[k] = (rel, 1)
    else:
        frames = collect()
    log('textures: %d' % len(frames))
    jobs = [(rel, nf, F, mod, compress) for rel, nf in frames.values()]
    stats = {}
    errs = []
    t0 = time.time()
    with Pool(max(1, (os.cpu_count() or 2) - 1)) as p:
        for i, (st, msg) in enumerate(p.imap_unordered(job, jobs, chunksize=8)):
            stats[st] = stats.get(st, 0) + 1
            if st == 'error':
                errs.append(msg)
            if progress and i % 50 == 0:
                progress(i / max(1, len(jobs)))
            if i % 2000 == 0:
                log('  %d/%d textures (%ds)' % (i, len(jobs), time.time() - t0))
    log('textures done: %s' % stats)
    return stats, errs


if __name__ == '__main__':
    run(float(sys.argv[1]), sys.argv[2], sys.argv[3:] or None, os.environ.get('CRISP_COMPRESS') == '1')
