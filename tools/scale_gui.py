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


def patch_text(text):
    """Small layout fixes that don't depend on the scale.

    continuous_focus_window: its position comes from `continuous_focus_position` in common/national_focus (pixels,
    not scaled - editing common/ would change the ironman/achievement checksum). At xF the tree is F times larger,
    so the panel can land on top of focuses. Making it moveable lets the player drag it aside.
    """
    m = re.search(r'name\s*=\s*"continuous_focus_window"', text)
    if not m or re.search(r'moveable\s*=\s*yes', text[m.end():m.end() + 400]):
        return text
    tail = text[m.end():]
    tail = re.sub(r'\n[ \t]*drag_scroll\s*=\s*\{[^}]*\}', '', tail, count=1)  # dragging moves the panel instead
    return text[:m.end()] + '\n\t\t\t\t\tmoveable = yes' + tail


def main(F, mod):
    files = vfs('interface', ('.gui', '.gfx'))
    total = 0
    nfiles = 0
    for key, (rel, ab) in sorted(files.items()):
        kind = 'gui' if rel.lower().endswith('.gui') else 'gfx'
        text = open(ab, 'rb').read().decode('latin-1')
        new, n = process_text(text, kind, F)
        patched = patch_text(new or text) if kind == 'gui' else (new or text)
        if patched != (new or text):
            new, n = patched, n + 1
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
