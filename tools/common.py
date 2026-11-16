"""Shared paths and the virtual filesystem of the game (base game + integrated DLC + DLC + optional mods)."""
import os, re, sys, glob

STEAM_APP_ID = '394360'
FPS_MAP_WORKSHOP_ID = '2404689961'


def _steam_roots():
    roots = []
    try:
        import winreg
        for hive, key in ((winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam'),
                          (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Valve\Steam')):
            try:
                with winreg.OpenKey(hive, key) as k:
                    for name in ('SteamPath', 'InstallPath'):
                        try:
                            roots.append(winreg.QueryValueEx(k, name)[0])
                        except OSError:
                            pass
            except OSError:
                pass
    except ImportError:
        pass
    home = os.path.expanduser('~')
    roots += [os.path.join(home, 'Library', 'Application Support', 'Steam'),  # macOS
              os.path.join(home, '.steam', 'steam'), os.path.join(home, '.local', 'share', 'Steam')]  # Linux
    roots = [r for r in roots if os.path.isdir(r)]
    libs = []
    for r in roots:
        libs.append(r)
        vdf = os.path.join(r, 'steamapps', 'libraryfolders.vdf')
        if os.path.exists(vdf):
            txt = open(vdf, encoding='utf-8', errors='ignore').read()
            libs += [p.replace('\\\\', '\\') for p in re.findall(r'"path"\s*"([^"]+)"', txt)]
    out = []
    for l in libs:
        if l and os.path.normcase(os.path.normpath(l)) not in [os.path.normcase(os.path.normpath(x)) for x in out]:
            out.append(l)
    return out


def is_game(p):
    return bool(p) and os.path.isdir(os.path.join(p, 'interface')) and os.path.isdir(os.path.join(p, 'gfx', 'fonts'))


def find_game():
    env = os.environ.get('HOI4_GAME')
    if is_game(env):
        return env
    for lib in _steam_roots():
        p = os.path.join(lib, 'steamapps', 'common', 'Hearts of Iron IV')
        if is_game(p):
            return p
    for d in 'CDEFGH':
        for p in (d + r':\SteamLibrary\steamapps\common\Hearts of Iron IV',
                  d + r':\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV'):
            if is_game(p):
                return p
    return None


def find_workshop_item(item_id):
    game = find_game()
    cands = []
    if game:
        cands.append(os.path.join(os.path.dirname(os.path.dirname(game)), 'workshop', 'content', STEAM_APP_ID, item_id))
    for lib in _steam_roots():
        cands.append(os.path.join(lib, 'steamapps', 'workshop', 'content', STEAM_APP_ID, item_id))
    for c in cands:
        if os.path.isdir(c):
            return c
    return None


def documents_dir():
    """Real 'Documents' folder (handles OneDrive redirection)."""
    if os.name != 'nt':
        return os.path.join(os.path.expanduser('~'), 'Documents')
    try:
        import ctypes
        buf = ctypes.create_unicode_buffer(260)
        ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf)  # CSIDL_PERSONAL
        if buf.value:
            return buf.value
    except Exception:
        pass
    return os.path.join(os.path.expanduser('~'), 'Documents')


def user_dir():
    if sys.platform.startswith('linux'):
        p = os.path.join(os.path.expanduser('~'), '.local', 'share', 'Paradox Interactive', 'Hearts of Iron IV')
        if os.path.isdir(p):
            return p
    return os.path.join(documents_dir(), 'Paradox Interactive', 'Hearts of Iron IV')


def mod_root():
    return os.path.join(user_dir(), 'mod')


GAME = find_game() or ''
# extra content roots (other mods of a playset, in load order) -> their interface/gfx get scaled too
EXTRA_ROOTS = [p for p in os.environ.get('CRISP_EXTRA_ROOTS', '').split(';') if p.strip()]


def set_extra_roots(paths):
    global EXTRA_ROOTS, _INDEX
    EXTRA_ROOTS = list(paths)
    _INDEX = None


def roots():
    """Virtual filesystem roots, lowest priority first."""
    if not GAME:
        raise RuntimeError('Hearts of Iron IV not found. Set HOI4_GAME to the game folder.')
    r = [GAME]
    r += sorted(glob.glob(GAME + '/integrated_dlc/*/'))
    r += sorted(glob.glob(GAME + '/dlc/*/'))
    r += EXTRA_ROOTS
    return [x.rstrip('/\\') for x in r]


def vfs(pattern_dir, exts):
    """Map relative path (lowercase, '/') -> (relative path, absolute path); later roots override."""
    out = {}
    for r in roots():
        base = os.path.join(r, pattern_dir)
        if not os.path.isdir(base):
            continue
        for dp, dn, fn in os.walk(base):
            for f in fn:
                if f.lower().endswith(exts):
                    ab = os.path.join(dp, f)
                    rel = os.path.relpath(ab, r).replace('\\', '/')
                    out[rel.lower()] = (rel, ab)
    return out


_INDEX = None


def find_file(rel):
    global _INDEX
    if _INDEX is None:
        _INDEX = {k: ab for k, (r, ab) in vfs('gfx', ('.dds', '.tga', '.png', '.fnt')).items()}
    return _INDEX.get(rel.replace('\\', '/').lower())
