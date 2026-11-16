import struct
import numpy as np
from PIL import Image


def _shift(mask):
    if mask == 0:
        return 0, 0
    s = (mask & -mask).bit_length() - 1
    bits = bin(mask).count('1')
    return s, bits


def read_dds(path):
    """Return (PIL RGBA image, has_mips)."""
    b = open(path, 'rb').read()
    if b[:4] != b'DDS ':
        # some mods ship PNG/TGA files with a .dds extension; the engine sniffs the content, so do we
        import io
        im = Image.open(io.BytesIO(b))
        im.load()
        return im.convert('RGBA'), False
    h, w = struct.unpack('<II', b[12:20])
    mips = struct.unpack('<I', b[28:32])[0]
    pf_flags = struct.unpack('<I', b[80:84])[0]
    fourcc = b[84:88]
    bpp, rm, gm, bm, am = struct.unpack('<IIIII', b[88:108])
    has_mips = mips > 1
    if not (pf_flags & 0x4) and bpp in (16, 24, 32):  # uncompressed
        bytespp = bpp // 8
        n = w * h * bytespp
        data = np.frombuffer(b, dtype=np.uint8, count=n, offset=128)
        if bytespp == 4:
            px = data.view('<u4').astype(np.uint64)
        elif bytespp == 2:
            px = data.view('<u2').astype(np.uint64)
        else:
            d = data.reshape(-1, 3).astype(np.uint64)
            px = d[:, 0] | (d[:, 1] << 8) | (d[:, 2] << 16)
        chans = []
        has_alpha = (pf_flags & 0x1) and am
        for m in (rm, gm, bm, am if has_alpha else 0):
            if m == 0:
                chans.append(np.full(px.shape, 255, np.uint8))
                continue
            s, bits = _shift(m)
            v = (px & m) >> s
            maxv = (1 << bits) - 1
            chans.append(((v * 255 + maxv // 2) // maxv).astype(np.uint8))
        arr = np.stack(chans, -1).reshape(h, w, 4)
        return Image.fromarray(arr, 'RGBA'), has_mips
    if fourcc == b'DX10':
        fmt = struct.unpack('<I', b[128:132])[0]
        srgb = {72: 71, 75: 74, 78: 77, 99: 98, 29: 28, 91: 87, 93: 88}  # sRGB -> plain twin, same bytes
        if fmt in srgb and fmt not in (91, 93, 29):
            import io
            im = Image.open(io.BytesIO(b[:128] + struct.pack('<I', srgb[fmt]) + b[132:]))
            im.load()
            return im.convert('RGBA'), has_mips
        if fmt in (87, 88, 90, 91, 28, 29, 27):
            data = np.frombuffer(b, dtype=np.uint8, count=w * h * 4, offset=148).reshape(h, w, 4)
            if fmt in (87, 88, 90, 91):
                data = data[:, :, [2, 1, 0, 3]]
            arr = np.array(data)
            if fmt in (88, 90):
                arr[:, :, 3] = 255
            return Image.fromarray(arr, 'RGBA'), has_mips
    if fourcc == b'RXGB':  # DXT5 with red stored in alpha (old normal-map trick)
        import io
        im = Image.open(io.BytesIO(b[:84] + b'DXT5' + b[88:]))
        im.load()
        r, g, bb, a = im.convert('RGBA').split()
        return Image.merge('RGBA', (a, g, bb, Image.new('L', im.size, 255))), has_mips
    im = Image.open(path)
    im.load()
    return im.convert('RGBA'), has_mips


def write_dds(path, im, mips=False):
    im = im.convert('RGBA')
    w, h = im.size
    levels = [im]
    if mips:
        cur = im
        while cur.size != (1, 1):
            nw, nh = max(1, cur.size[0] // 2), max(1, cur.size[1] // 2)
            cur = cur.convert('RGBa').resize((nw, nh), Image.BOX).convert('RGBA')
            levels.append(cur)
    flags = 0x1 | 0x2 | 0x4 | 0x1000 | 0x8  # caps|height|width|pixelformat|pitch
    caps = 0x1000
    if mips:
        flags |= 0x20000
        caps |= 0x8 | 0x400000
    hdr = struct.pack('<4sIIIIIII', b'DDS ', 124, flags, h, w, w * 4, 0, len(levels) if mips else 0)
    hdr += b'\0' * 44
    hdr += struct.pack('<II4sIIIII', 32, 0x41, b'\0\0\0\0', 32, 0x00ff0000, 0x0000ff00, 0x000000ff, 0xff000000)
    hdr += struct.pack('<IIIII', caps, 0, 0, 0, 0)
    assert len(hdr) == 128
    with open(path, 'wb') as f:
        f.write(hdr)
        for lv in levels:
            a = np.asarray(lv, dtype=np.uint8)
            f.write(a[:, :, [2, 1, 0, 3]].tobytes())


def read_any(path):
    if path.lower().endswith('.dds'):
        return read_dds(path)
    im = Image.open(path)
    im.load()
    return im.convert('RGBA'), False


def write_any(path, im, mips=False):
    pl = path.lower()
    if pl.endswith('.dds'):
        write_dds(path, im, mips)
    elif pl.endswith('.tga'):
        im.convert('RGBA').save(path, format='TGA', compression=None)
    else:
        im.save(path)
