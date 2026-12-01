"""Scale geometry in all interface .gui/.gfx files by factor F and write changed files to the mod."""
import os, re, sys, json
from pdxparse import walk
from common import vfs

NUM = re.compile(r'^-?\d+(\.\d+)?$')

GUI_BLOCK_KEYS = {
    'position', 'size', 'bordersize', 'slotsize', 'tilesize', 'margin', 'padding', 'background_margin',
    'show_position', 'hide_position', 'closed_position', 'open_position', 'peek_position',
    'peek_check_top_left', 'peek_check_size', 'pdx_tooltip_anchor', 'offset', 'min', 'max',
}
GEOM_SUBKEYS = {'x', 'y', 'width', 'height', 'top', 'bottom', 'left', 'right'}
GUI_SCALAR_KEYS = {'maxwidth', 'maxheight', 'spacing', 'vertical_scroll_step'}

GFX_BLOCK_KEYS = {'bordersize', 'size'}
GFX_SCALAR_KEYS = {  # (block type, key)
    ('piecharttype', 'size'), ('circularprogressbartype', 'size'), ('linecharttype', 'linewidth'),
}

VAR_YES = re.compile(r'(^|_)(x|y|w|h|width|height|heigth|pos|size|column|row|offset|margin|border|left|right|top|bottom|spacing|gap)(_|$|\d)|width|height|heigth|pos_|_pos|column|_col_|row\d|statsrow|ratiorow|columnpos|^@[a-z]+[xywh]$')
VAR_NO = re.compile(r'scale|slots|fade|time|alpha|speed|delay')
# a geometry ending always wins: @bar_time_remaining_pos_x is a position
GEOM_END = re.compile(r'(_x|_y|_w|_h|width|height|heigth|size|pos|offset|spacing|margin)(_?\d+)?$')


def scale_val(v, F):
    q = '"' if v.startswith('"') else ''
    raw = v.strip('"')
    if not NUM.match(raw):
        return None
    if '.' in raw:
        nv = float(raw) * F
        s = ('%.3f' % nv).rstrip('0').rstrip('.')
    else:
        s = str(int(round(int(raw) * F)))
    return q + s + q


def should_scale(kind, path, key):
    k = key.lower()
    parent = path[-1] if path else ''
    if kind == 'gui':
        if k.startswith('@'):
            if GEOM_END.search(k):
                return True
            return bool(VAR_YES.search(k)) and not VAR_NO.search(k)
        if parent in GUI_BLOCK_KEYS and k in GEOM_SUBKEYS:
            return True
        if k in GUI_SCALAR_KEYS:
            return True
        return False
    else:
        if k.startswith('@'):
            return bool(VAR_YES.search(k)) and not VAR_NO.search(k)
        # skip anything inside map-world types
        if any(p in ('animatedmaptext', 'arrowtype', 'animation') for p in path):
            return False
        if parent in GFX_BLOCK_KEYS and k in ('x', 'y', 'width', 'height'):
            return True
        if (parent, k) in GFX_SCALAR_KEYS:
            return True
        return False


def process_text(text, kind, F):
    edits = []
    for path, key, val, s, e in walk(text):
        if should_scale(kind, path, key):
            nv = scale_val(val, F)
            if nv is not None and nv != val:
                edits.append((s, e, nv))
    if not edits:
        return None, 0
    out = []
    last = 0
    for s, e, nv in edits:
        out.append(text[last:s])
        out.append(nv)
        last = e
    out.append(text[last:])
    return ''.join(out), len(edits)


CF_POS = re.compile(r'continuous_focus_position\s*=\s*\{([^}]*)\}')
POS_Y = re.compile(r'(position\s*=\s*\{[^}]*?\by\s*=\s*)(-?\d+)')


def continuous_focus_shift(F):
    """Pixels to push the continuous focus panel down so it never lands on focuses.

    The engine puts the panel at `continuous_focus_position` (common/national_focus, tree pixels). The tree is
    F times taller, that number is not, and common/ can't be touched (checksum). The right place would be y*F,
    i.e. y + (F-1)*y; one .gui serves every tree, so use the largest y of all trees: the panel is then at or
    below its right place everywhere (shorter trees get some empty scroll space above it).
    """
    top = 0
    for rel, ab in vfs('common/national_focus', ('.txt',)).values():
        text = re.sub(r'#[^\n]*', '', open(ab, 'rb').read().decode('latin-1'))
        for m in CF_POS.finditer(text):
            y = re.search(r'\by\s*=\s*(-?\d+)', m.group(1))
            if y:
                top = max(top, int(y.group(1)))
    return int(round((F - 1) * top))


def shift_continuous_focus(text, K):
    """Move the content of `continuous_focus_window` K px down inside the window (already scaled text).

    The window itself stays where the engine puts it and gets K px taller (so the scroll area still reaches the
    panel); its background and drag_scroll move into an inner window, the top K px stay empty and click-through.
    """
    m = re.search(r'name\s*=\s*"continuous_focus_window"', text)
    if not m or K <= 0 or 'continuous_focus_bg' in text:
        return text
    start = text.index('{', text.rfind('containerWindowType', 0, m.start()))
    depth, end = 0, None
    for i in range(start, len(text)):
        if text[i] == '{':
            depth += 1
        elif text[i] == '}':
            depth -= 1
            if depth == 0:
                end = i
                break
    if end is None:
        return text
    body = text[start + 1:end]
    sm = re.search(r'size\s*=\s*\{\s*width\s*=\s*(\d+)\s+height\s*=\s*(\d+)\s*\}', body)
    if not sm:
        return text
    w, h = int(sm.group(1)), int(sm.group(2))
    bg = re.search(r'\n[ \t]*background\s*=\s*\{[^}]*\}', body)
    drag = re.search(r'\n[ \t]*drag_scroll\s*=\s*\{[^}]*\}', body)
    if not bg:
        return text
    # children: add K to the y of every `position` that belongs to a direct child
    out, depth, i = [], 0, 0
    for t in re.finditer(r'[{}]|position\s*=\s*\{[^}]*\}', body):
        tok = t.group(0)
        if tok == '{':
            depth += 1
        elif tok == '}':
            depth -= 1
        elif depth == 1:
            out.append(body[i:t.start()])
            out.append(POS_Y.sub(lambda g: g.group(1) + str(int(g.group(2)) + K), tok, count=1))
            i = t.end()
    out.append(body[i:])
    body = ''.join(out)
    inner = ('\n\t\t\t\t\tcontainerWindowType = {\n\t\t\t\t\t\tname = "continuous_focus_bg"\n'
             '\t\t\t\t\t\tposition = { x=0 y=%d }\n\t\t\t\t\t\tsize = { width = %d height = %d }\n%s%s\n\t\t\t\t\t}'
             % (K, w, h, ('\t' + drag.group(0).strip('\n') + '\n') if drag else '',
                bg.group(0).strip('\n').replace('\n', '\n\t')))
    if drag:
        body = body.replace(drag.group(0), '', 1)
    body = body.replace(bg.group(0), inner, 1)
    body = body.replace(sm.group(0), 'size = { width = %d height = %d }' % (w, h + K), 1)
    return text[:start + 1] + body + text[end:]


def main(F, mod):
    files = vfs('interface', ('.gui', '.gfx'))
    total = 0
    nfiles = 0
    shift = continuous_focus_shift(F)
    for key, (rel, ab) in sorted(files.items()):
        kind = 'gui' if rel.lower().endswith('.gui') else 'gfx'
        text = open(ab, 'rb').read().decode('latin-1')
        new, n = process_text(text, kind, F)
        if kind == 'gui' and shift and 'continuous_focus_window' in text:
            moved = shift_continuous_focus(new or text, shift)
            if moved != (new or text):
                new, n = moved, n + 1
        if new is None:
            continue
        dst = os.path.join(mod, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(new.encode('latin-1'))
        total += n
        nfiles += 1
    print('gui/gfx files written', nfiles, 'values scaled', total)


if __name__ == '__main__':
    main(float(sys.argv[1]), sys.argv[2])
