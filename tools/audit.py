"""Static audit of the crisp UI mod."""
import os, re, sys, struct, collections, math
from pdxparse import blocks, walk
from common import vfs, find_file, GAME

F = float(sys.argv[1])
MOD = sys.argv[2]


def dims(p):
    pl = p.lower()
    b = open(p, 'rb').read(32)
    if b[:4] != b'DDS ' and pl.endswith('.dds'):  # PNG/TGA saved with a .dds name
        from PIL import Image
        return Image.open(p).size
    if pl.endswith('.dds'):
        h, w = struct.unpack('<II', b[12:20])
        return w, h
    if pl.endswith('.tga'):
        return struct.unpack('<HH', b[12:16])
    from PIL import Image
    return Image.open(p).size


def resolve(rel):
    rel = re.sub(r'/+', '/', rel.replace('\\', '/'))
    p = find_file(rel)
    if p:
        return rel, p
    for alt in ('.dds', '.tga', '.png'):
        c = os.path.splitext(rel)[0] + alt
        p = find_file(c)
        if p:
            return c, p
    return rel, None


def modpath(rel):
    p = os.path.join(MOD, rel)
    if os.path.exists(p):
        return p
    # case-insensitive fallback
    d = os.path.dirname(p)
    if os.path.isdir(d):
        low = os.path.basename(p).lower()
        for f in os.listdir(d):
            if f.lower() == low:
                return os.path.join(d, f)
    return None


problems = collections.defaultdict(list)
sprites = {}
for key, (rel, ab) in vfs('interface', ('.gfx',)).items():
    text = open(ab, 'rb').read().decode('latin-1')
    g = {}
    sub = collections.defaultdict(dict)
    for path, bid, k, v in blocks(text):
        g.setdefault(bid, (path, {}))[1][k.lower()] = v.strip('"')
    for bid, (path, d) in g.items():
        if 'name' in d and path and path[-1].endswith('type'):
            sprites[d['name'].lower()] = (path[-1], d, rel)

# 1. every sprite texture must exist upscaled in the mod with the right size
checked = 0
for name, (typ, d, src) in sprites.items():
    if typ == 'arrowtype':
        continue
    for k in ('texturefile', 'texturefile1', 'texturefile2'):
        if k not in d or not re.search(r'\.(dds|tga|png)$', d[k], re.I):
            continue
        if re.sub(r'/+', '/', d[k].replace('\\', '/')).lower().startswith('gfx/fonts/'):
            continue
        rel, orig = resolve(d[k])
        if not orig:
            problems['texture missing in game too (ignored by engine)'].append(rel)
            continue
        mp = modpath(rel)
        if not mp:
            problems['NOT UPSCALED'].append('%s (%s, %s)' % (rel, name, src))
            continue
        checked += 1
        (w, h), (nw, nh) = dims(orig), dims(mp)
        nf = int(float(d.get('noofframes', '1'))) if k == 'texturefile' else 1
        if abs(nh - h * F) > 1.01 or abs(nw - w * F) > max(1.01, nf):
            problems['WRONG SIZE'].append('%s %sx%s -> %sx%s' % (rel, w, h, nw, nh))
        if nf > 1 and w % nf == 0 and nw % nf != 0:
            problems['FRAMES NOT DIVISIBLE'].append('%s frames=%d %d' % (rel, nf, nw))
        if nf > 1 and w % nf != 0:
            problems['frames not divisible in vanilla either (info)'].append(rel)

# 2. cornered tiles: scaled borders must fit into texture
for key, (rel, ab) in vfs('interface', ('.gfx',)).items():
    mp = os.path.join(MOD, rel)
    text = open(mp if os.path.exists(mp) else ab, 'rb').read().decode('latin-1')
    g = {}
    for path, bid, k, v in blocks(text):
        g.setdefault(bid, (path, {}))[1][k.lower()] = v.strip('"')
    # need nested bordersize: collect by parent id
    toks = list(walk(text))
for name, (typ, d, src) in sprites.items():
    pass

print('textures checked', checked)
for k, v in problems.items():
    print('==', k, len(v))
    for x in v[:15]:
        print('   ', x)
