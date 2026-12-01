"""Crisp UI core: build the mod and hook it into the Paradox launcher.

Used by the GUI (crisp_ui_app.py) and the command line:

    python crisp.py build --scale 1.4 [--font crisp|hoi4|custom] [--font-file a.ttf;b.ttf]
                          [--playset] [--compress] [--out DIR] [--no-install]
    python crisp.py playset          # show mods of the active launcher playset
"""
import os, sys, json, time, shutil, sqlite3, uuid, argparse, re

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import common  # noqa: E402



def supported_version():
    """'1.20.*' for game 1.20.x - the launcher marks mods with an older major.minor as outdated."""
    v = game_version().split('.')
    return '%s.%s.*' % (v[0], v[1]) if len(v) >= 2 and v[0].isdigit() else '1.*'
PRESETS = [  # label, factor - tested sizes
    ('1080p  -  x1.0', 1.0),
    ('1440p  -  x1.25', 1.25),
    ('1440p  -  x1.4', 1.4),
    ('4K  -  x1.9', 1.9),
    ('4K  -  x2.1', 2.1),
]

# custom size: screen -> suggested factor (UI about as big as vanilla UI scale 1.4 on 1440p, by screen height)
SCREENS = [  # label, height in px
    ('1080p (1920x1080)', 1080),
    ('1200p (1920x1200)', 1200),
    ('1440p (2560x1440)', 1440),
    ('Ultrawide 1440p (3440x1440)', 1440),
    ('1600p (2560x1600)', 1600),
    ('4K (3840x2160)', 2160),
    ('5K (5120x2880)', 2880),
]
SCALE_MIN, SCALE_MAX, SCALE_STEP = 1.0, 2.5, 0.05
SCALE_VALUES = ['%.2f' % (SCALE_MIN + i * SCALE_STEP) for i in range(int(round((SCALE_MAX - SCALE_MIN) / SCALE_STEP)) + 1)]


def recommended_scale(screen_height):
    """Preset-like factor for a screen height: 1080p 1.0, 1440p 1.4, 4K 2.1 (proportional in between)."""
    if screen_height >= 2160:
        f = 2.1 * screen_height / 2160
    elif screen_height >= 1440:
        f = 1.4 * screen_height / 1440
    else:
        f = max(1.0, screen_height / 1080)
    return min(SCALE_MAX, round(f * 20) / 20)


def preset_for(screen_height):
    """Label of the tested preset for this screen."""
    f = recommended_scale(screen_height)
    return min(PRESETS, key=lambda p: abs(p[1] - f))[0]


def is_preset(f):
    return any(abs(f - p) < 1e-6 for _, p in PRESETS)


def slug(text):
    s = re.sub(r'[^a-z0-9]+', '_', (text or '').lower()).strip('_')
    return s[:30]


def mod_name(scale, tag=''):
    return 'crisp_ui_%s%s' % (str(float(scale)).rstrip('0').rstrip('.').replace('.', ''), '_' + slug(tag) if tag else '')


def display_name(scale, tag=''):
    return 'Crisp UI x%s%s' % (str(float(scale)).rstrip('0').rstrip('.'), ' (%s)' % tag if tag else '')


# ---------------------------------------------------------------- launcher
def launcher_db():
    return os.path.join(common.user_dir(), 'launcher-v2.sqlite')


def launcher_running():
    try:
        if os.name == 'nt':
            import subprocess
            out = subprocess.run(['tasklist'], capture_output=True, text=True, errors='ignore').stdout.lower()
            return 'paradox launcher' in out or 'hoi4.exe' in out
        import subprocess
        out = subprocess.run(['ps', '-A'], capture_output=True, text=True, errors='ignore').stdout.lower()
        return 'paradox launcher' in out or ' hoi4' in out
    except Exception:
        return False


def _ro():
    db = launcher_db()
    if not os.path.exists(db):
        return None
    return sqlite3.connect('file:%s?mode=ro' % db.replace(chr(92), '/'), uri=True)


def list_playsets():
    """-> [(id, name, is_active)] of launcher playsets, active first."""
    c = _ro()
    if not c:
        return []
    try:
        rows = c.execute('select id, name, isActive from playsets where isRemoved = 0 or isRemoved is null').fetchall()
    finally:
        c.close()
    return sorted(((i, n, bool(a)) for i, n, a in rows), key=lambda r: (not r[2], r[1].lower()))


def playset_mods(playset_id):
    """-> [(name, dir)] enabled mods of a playset in load order (Crisp UI itself excluded)."""
    c = _ro()
    if not c or not playset_id:
        return []
    try:
        mods = c.execute('''select m.displayName, m.dirPath, m.gameRegistryId from playsets_mods pm
                            join mods m on m.id = pm.modId
                            where pm.playsetId = ? and pm.enabled = 1 order by pm.position''', (playset_id,)).fetchall()
    finally:
        c.close()
    out = []
    for name, d, reg in mods:
        if reg and reg.startswith('mod/crisp_ui_'):
            continue  # never build on top of ourselves
        if d and os.path.isdir(d):
            out.append((name, d))
    return out


def active_playset():
    """-> (playset_name, [(name, dir)]) of the active launcher playset."""
    for i, n, a in list_playsets():
        if a:
            return n, playset_mods(i)
    return None, []


def install_into_launcher(scale, mod_dir, log=print, playset_id=None, tag=''):
    """Register the mod, enable it LAST in the active playset (disabling other Crisp UI versions),
    and write dlc_load.json. Makes a backup of the launcher database first."""
    name = os.path.basename(os.path.normpath(mod_dir))
    reg = 'mod/%s.mod' % name
    db = launcher_db()
    if os.path.exists(db):
        shutil.copy2(db, db + '.crispui-backup')
        active = False
        c = sqlite3.connect(db)
        try:
            row = c.execute('select id from mods where gameRegistryId = ?', (reg,)).fetchone()
            now = int(time.time() * 1000)
            if row:
                mid = row[0]
                c.execute("update mods set dirPath = ?, displayName = ?, status = 'ready_to_play' where id = ?",
                          (mod_dir, display_name(scale, tag), mid))
            else:
                mid = str(uuid.uuid4())
                c.execute('''insert into mods (id, gameRegistryId, displayName, version, tags, requiredVersion, dirPath,
                             status, source, createdDate, isMetadataApplied, metadataStatus, keepLatest)
                             values (?, ?, ?, '1.2', '["Graphics","Fixes"]', ?, ?, 'ready_to_play', 'local', ?, 0, 'not_applied', 1)''',
                          (mid, reg, display_name(scale, tag), supported_version(), mod_dir, now))
            ps = (c.execute('select id, name, isActive from playsets where id = ?', (playset_id,)).fetchone() if playset_id
                  else c.execute('select id, name, isActive from playsets where isActive = 1').fetchone())
            active = bool(ps and ps[2])
            if ps:
                # disable other Crisp UI versions in this playset
                for (oid,) in c.execute("select id from mods where gameRegistryId like 'mod/crisp_ui_%' and id != ?", (mid,)).fetchall():
                    c.execute('update playsets_mods set enabled = 0 where playsetId = ? and modId = ?', (ps[0], oid))
                c.execute('delete from playsets_mods where playsetId = ? and modId = ?', (ps[0], mid))
                pos = c.execute('select coalesce(max(position), -1) + 1 from playsets_mods where playsetId = ?', (ps[0],)).fetchone()[0]
                c.execute('insert into playsets_mods (playsetId, modId, enabled, position) values (?, ?, 1, ?)', (ps[0], mid, pos))
                log('enabled in playset "%s" (last in load order)' % ps[1])
            else:
                log('no playset found - enable "%s" in the launcher manually' % display_name(scale, tag))
            c.commit()
        finally:
            c.close()
    else:
        active = True
    if not active:
        return  # dlc_load.json mirrors the ACTIVE playset; the launcher rewrites it when that playset is played
    # dlc_load.json (used when the game is started without the launcher)
    dl = os.path.join(common.user_dir(), 'dlc_load.json')
    data = {'enabled_mods': [], 'disabled_dlcs': []}
    if os.path.exists(dl):
        try:
            data = json.load(open(dl, encoding='utf-8'))
        except Exception:
            pass
    mods = [m for m in data.get('enabled_mods', []) if not re.match(r'mod/crisp_ui_', m)]
    mods.append(reg)
    data['enabled_mods'] = mods
    json.dump(data, open(dl, 'w', encoding='utf-8'), indent=2)


def set_ui_scale_1():
    p = os.path.join(common.user_dir(), 'settings.txt')
    if not os.path.exists(p):
        return False
    t = open(p, encoding='utf-8', errors='ignore').read()
    t2 = re.sub(r'(\bgui_scale\s*=\s*)[0-9.]+', r'\g<1>1.000000', t)
    if t2 != t:
        shutil.copy2(p, p + '.crispui-backup')
        open(p, 'w', encoding='utf-8').write(t2)
    return True


def game_language():
    try:
        t = open(os.path.join(common.user_dir(), 'settings.txt'), encoding='utf-8', errors='ignore').read()
        return (re.search(r'(?m)^\s*language\s*=\s*"?(\w+)', t) or [None, ''])[1]
    except Exception:
        return ''


def descriptor_name(d):
    """name="..." from a mod folder's descriptor.mod (what the game uses for dependencies)."""
    try:
        t = open(os.path.join(d, 'descriptor.mod'), encoding='utf-8', errors='ignore').read()
        m = re.search(r'(?m)^\s*name\s*=\s*"([^"]*)"', t)
        return m.group(1) if m else None
    except OSError:
        return None


def write_descriptor(scale, mod_dir, tag='', mods=()):
    # The game does NOT load mods in playset order: without dependencies Crisp UI may load before
    # the mods it scales and their unscaled .gui/.fnt files win. A dependency forces it to load after them.
    deps = [n for n in (descriptor_name(d) for d in mods) if n]
    dep_txt = ('dependencies={\n%s}\n' % ''.join('\t"%s"\n' % n for n in deps)) if deps else ''
    desc = ('version="1.2"\ntags={\n\t"Graphics"\n\t"Fixes"\n}\nname="%s"\n%ssupported_version="%s"\n'
            % (display_name(scale, tag), dep_txt, supported_version()))
    open(os.path.join(mod_dir, 'descriptor.mod'), 'w', encoding='utf-8').write(desc)
    outer = os.path.join(os.path.dirname(mod_dir), os.path.basename(mod_dir) + '.mod')
    if os.path.normcase(os.path.dirname(mod_dir)) == os.path.normcase(common.mod_root()):
        open(outer, 'w', encoding='utf-8').write(desc + 'path="%s"\n' % mod_dir.replace('\\', '/'))


# ---------------------------------------------------------------- build
def stage(progress, a, b):
    """map a 0..1 sub-progress onto a..b of the whole build"""
    return (lambda x: progress(a + (b - a) * x)) if progress else None


def mod_has_ui(d):
    """Mods without interface/fonts/sprites (music, sound, balance) don't need to be baked into the build."""
    return any(os.path.isdir(os.path.join(d, p)) for p in ('interface', os.path.join('gfx', 'interface'),
                                                            os.path.join('gfx', 'fonts'), os.path.join('gfx', 'leaders')))


def _dir_size(d):
    t = 0
    for dp, dn, fn in os.walk(d):
        for f in fn:
            try:
                t += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    return t


def estimate_gb(scale, mods=(), compress=None):
    """Rough disk size of a build in GB (vanilla x1.4 is about 3.3 GB uncompressed)."""
    if compress is None:
        compress = scale >= 1.8
    size = 1.7 * scale * scale
    for d in mods:
        mb = sum(_dir_size(os.path.join(d, p)) for p in (os.path.join('gfx', 'interface'), os.path.join('gfx', 'leaders')))
        size += mb / 1e9 * scale * scale * 1.5
    return round(size * (0.4 if compress else 1.0), 1)


def game_version():
    try:
        return json.load(open(os.path.join(common.GAME, 'launcher-settings.json'), encoding='utf-8')).get('rawVersion', '')
    except Exception:
        return ''


def mods_stamp(mods):
    """Fingerprint of the interface files of each mod (paths, sizes, dates): changes when a mod updates."""
    import hashlib
    out = {}
    for d in mods or []:
        h = hashlib.sha1()
        for sub in ('interface', os.path.join('gfx', 'fonts')):  # layouts and fonts: stale copies break the UI
            for dp, dn, fn in sorted(os.walk(os.path.join(d, sub))):
                dn.sort()
                for f in sorted(fn):
                    try:
                        st = os.stat(os.path.join(dp, f))
                    except OSError:
                        continue
                    h.update(('%s|%d|%d;' % (os.path.join(dp, f)[len(d):], st.st_size, int(st.st_mtime))).encode('utf-8', 'replace'))
        out[d] = h.hexdigest()
    return out


def outdated_reason(out_dir):
    """None if the build in out_dir matches the current game and mods, else a short English reason."""
    r = outdated_info(out_dir)
    if not r:
        return None
    return ('The game was updated (%s -> %s).' % r[1:]) if r[0] == 'game' else 'Mod updated: %s.' % r[1]


def outdated_info(out_dir):
    """None, ('game', old_version, new_version) or ('mods', 'Mod A, Mod B')."""
    try:
        info = json.load(open(os.path.join(out_dir, 'crisp_build.json'), encoding='utf-8'))
    except Exception:
        return None
    v = info.get('game_version')
    if v and v != game_version():
        return ('game', v, game_version())
    old = info.get('mods_stamp')
    if old:
        new = mods_stamp(info.get('mods'))
        changed = [descriptor_name(d) or os.path.basename(d) for d in new if old.get(d) != new[d]]
        if changed:
            return ('mods', ', '.join(changed))
    return None


def same_build(out_dir, scale, mods):
    """True if out_dir already holds a full build for this scale, mod list, game version and mod versions."""
    try:
        info = json.load(open(os.path.join(out_dir, 'crisp_build.json'), encoding='utf-8'))
    except Exception:
        return False
    return (info.get('scale') == float(scale) and info.get('mods') == list(mods or [])
            and info.get('game_version') == game_version()
            and info.get('mods_stamp', {}) == mods_stamp(mods))


def is_current(out_dir, scale, mods, font='crisp', font_files=None, cjk=None):
    """True if the build in out_dir is exactly what would be built now (nothing to do but enable it)."""
    if not same_build(out_dir, scale, mods):
        return False
    try:
        info = json.load(open(os.path.join(out_dir, 'crisp_build.json'), encoding='utf-8'))
    except Exception:
        return False
    if cjk is None:
        import fontgen
        cjk = game_language() in fontgen.CJK_LANGS
    return (info.get('font') == font and info.get('font_files', []) == list(font_files or [])
            and info.get('cjk', False) == bool(cjk))


def build(scale, out_dir=None, font='crisp', font_files=None, playset_mods=None, compress=None,
          install=True, log=print, fonts_only=False, playset_id=None, tag='', progress=None, cjk=None):
    """Build Crisp UI. playset_mods = list of mod directories (load order) whose UI is scaled too."""
    import scale_gui, upscale_tex, fontgen, fix_oversize
    scale = float(scale)
    if compress is None:
        compress = scale >= 1.8
    out_dir = out_dir or os.path.join(common.mod_root(), mod_name(scale, tag))
    t0 = time.time()
    common.set_extra_roots(playset_mods or [])
    os.environ['CRISP_EXTRA_ROOTS'] = ';'.join(playset_mods or [])  # for worker processes
    fontgen.configure(font, font_files)
    if cjk is None:
        cjk = game_language() in fontgen.CJK_LANGS
    if is_current(out_dir, scale, playset_mods, font, font_files, cjk):
        log('already up to date - nothing to rebuild')
        if progress:
            progress(1.0)
        write_descriptor(scale, out_dir, tag, playset_mods or [])
        if install:
            if os.path.normcase(os.path.dirname(out_dir)) == os.path.normcase(common.mod_root()):
                install_into_launcher(scale, out_dir, log, playset_id, tag)
            set_ui_scale_1()
        return out_dir
    if not fonts_only:
        if os.path.isdir(out_dir):
            log('removing old build ' + out_dir)
            shutil.rmtree(out_dir)
        os.makedirs(out_dir)
        log('[1/5] scaling interface layout x%s' % scale)
        scale_gui.main(scale, out_dir)
        if progress:
            progress(0.03)
        log('[2/5] upscaling interface textures')
        upscale_tex.run(scale, out_dir, compress=compress, log=log, progress=stage(progress, 0.03, 0.70))
        log('[3/5] upscaling portraits')
        upscale_tex.run(scale, out_dir, ['gfx/leaders'], compress=compress, log=log, progress=stage(progress, 0.70, 0.78))
    log('[4/5] rendering fonts (%s)' % font)
    fontgen.run(scale, out_dir, log=log, cjk=cjk, progress=stage(progress, 0.0 if fonts_only else 0.78, 0.97 if not fonts_only else 1.0))
    if not fonts_only:
        log('[5/5] final fixes')
        fix_oversize.run(out_dir, log=log)
    if progress:
        progress(1.0)
    write_descriptor(scale, out_dir, tag, playset_mods or [])
    json.dump({'scale': scale, 'mods': list(playset_mods or []), 'game_version': game_version(), 'font': font,
               'font_files': list(font_files or []), 'cjk': bool(cjk), 'mods_stamp': mods_stamp(playset_mods)},
              open(os.path.join(out_dir, 'crisp_build.json'), 'w', encoding='utf-8'), indent=1)
    if install:
        if os.path.normcase(os.path.dirname(out_dir)) == os.path.normcase(common.mod_root()):
            install_into_launcher(scale, out_dir, log, playset_id, tag)
        set_ui_scale_1()
        log('in-game UI scale set to 1.0')
    log('DONE in %d min: %s' % ((time.time() - t0) // 60 + 1, out_dir))
    return out_dir


def main():
    ap = argparse.ArgumentParser(description='Crisp UI for Hearts of Iron IV')
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build')
    b.add_argument('--scale', type=float, default=1.4)
    b.add_argument('--font', choices=['crisp', 'hoi4', 'custom'], default='crisp')
    b.add_argument('--font-file', default='', help='custom font(s), ";"-separated, light -> bold')
    b.add_argument('--playset', action='store_true', help='also scale the UI of mods in the active launcher playset')
    b.add_argument('--compress', action='store_true', default=None, help='DXT-compress large textures (default for >=1.8)')
    b.add_argument('--out', default=None)
    b.add_argument('--no-install', action='store_true', help="don't touch launcher/settings")
    b.add_argument('--cjk', action='store_true', default=None, help='include Chinese/Japanese/Korean fonts (auto: game language)')
    b.add_argument('--fonts-only', action='store_true', help='only re-render fonts of an existing build')
    sub.add_parser('playset')
    a = ap.parse_args()
    if a.cmd == 'playset':
        name, mods = active_playset()
        print('active playset:', name)
        for n, d in mods:
            print('  -', n, d)
        return
    if not SCALE_MIN <= a.scale <= SCALE_MAX:
        ap.error('--scale must be from %s to %s' % (SCALE_MIN, SCALE_MAX))
    if not is_preset(a.scale):
        print('note: x%s is not a tested size, small misalignments are possible' % a.scale)
    name, pm = active_playset() if a.playset else (None, [])
    mods = [d for n, d in pm if mod_has_ui(d)]
    tag = name if mods else ''
    out = a.out or os.path.join(common.mod_root(), mod_name(a.scale, tag))
    pid = next((i for i, n, act in list_playsets() if act), None) if a.playset else None
    build(a.scale, out, a.font, [f for f in a.font_file.split(';') if f] or None, mods, a.compress,
          not a.no_install, fonts_only=a.fonts_only, playset_id=pid, tag=tag, cjk=a.cjk)


if __name__ == '__main__':
    import multiprocessing
    multiprocessing.freeze_support()
    main()
