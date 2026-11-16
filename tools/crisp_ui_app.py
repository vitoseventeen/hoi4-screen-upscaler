"""Crisp UI installer - simple GUI. Run with:  python crisp_ui_app.py   (Windows / macOS / Linux)"""
import os, re, sys, time, json, threading, queue, tempfile, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

TITLE = 'Crisp UI for Hearts of Iron IV'


def system_font_dirs():
    if os.name == 'nt':
        return [os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts'),
                os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Windows', 'Fonts')]
    if sys.platform == 'darwin':
        return ['/System/Library/Fonts', '/Library/Fonts', os.path.expanduser('~/Library/Fonts')]
    return ['/usr/share/fonts', '/usr/local/share/fonts', os.path.expanduser('~/.fonts'),
            os.path.expanduser('~/.local/share/fonts')]


def scan_system_fonts():
    """-> {family: [regular_path, bold_path?]} for fonts that contain Cyrillic and Latin."""
    from PIL import ImageFont
    from fontTools.ttLib import TTFont
    fams = {}
    for d in system_font_dirs():
        if not os.path.isdir(d):
            continue
        for dp, dn, fn in os.walk(d):
            for f in fn:
                if not f.lower().endswith(('.ttf', '.otf')):
                    continue
                p = os.path.join(dp, f)
                try:
                    fam, style = ImageFont.truetype(p, 12).getname()
                    cm = TTFont(p, lazy=True, fontNumber=0).getBestCmap() or {}
                    if 0x416 not in cm or 0x41 not in cm:
                        continue
                except Exception:
                    continue
                style = (style or '').lower()
                if 'italic' in style or 'oblique' in style:
                    continue
                e = fams.setdefault(fam, {})
                if style in ('regular', 'book', 'normal', 'roman') or 'regular' not in e and style not in ('bold',):
                    e.setdefault('regular', p)
                if style == 'bold':
                    e['bold'] = p
    out = {}
    for fam, e in fams.items():
        if 'regular' in e:
            out[fam] = [e['regular']] + ([e['bold']] if 'bold' in e else [])
    return dict(sorted(out.items(), key=lambda kv: kv[0].lower()))


# ---------------------------------------------------------------- translations
STR = {
    'en': {
        'help': 'Help', 'language': 'Language',
        'game_folder': 'Game folder:', 'browse': 'Browse', 'ui_size': 'UI size:',
        'font': 'Font', 'f_crisp': 'Crisp (default)', 'f_hoi4': 'Original HOI4 weight',
        'f_system': 'System font', 'f_file': 'Font file', 'loading': '(loading...)', 'none_found': '(none found)',
        'playset': 'Playset', 'scale_mods': 'Scale these mods too', 'preview': 'Preview', 'install': 'Install',
        'mods_n': '%d mods', 'active': 'active', 'no_playsets': 'No playsets found',
        'no_ui_mods': 'No interface mods - vanilla interface.', 'ignored': '(no UI, ignored: %s)',
        'needs_gb': 'needs ~%s GB', 'left': '%d%%  ~%d min left',
        'm_preset': 'Recommended', 'm_custom': 'Custom', 'screen': 'Screen:', 'scale': 'Size: x',
        'custom_note': 'not tested: small misalignments are possible',
        'game_missing': 'Game not found. Choose the game folder.', 'game': 'Game: %s',
        'not_game': 'This is not a Hearts of Iron IV folder.', 'game_dialog': 'Hearts of Iron IV folder',
        'font_dialog': 'Font file(s) - regular and optionally bold',
        'choose_sys': 'Choose a system font.', 'choose_file': 'Choose a font file.',
        'no_fonts': 'could not list system fonts: %s', 'no_db': 'Could not read launcher playsets: %s',
        'out_game': 'The game was updated (%s -> %s). Press Install to rebuild.',
        'out_mods': 'Mod updated: %s. Press Install to rebuild.',
        'rendering': 'Rendering preview...', 'prev_ready': 'Preview ready.',
        'close_launcher': 'Close the Paradox launcher and the game first.\n\nContinue anyway?',
        'done': 'Done. %s is enabled, in-game UI scale set to 1.0.',
        'current': '%s is already installed and up to date. It is enabled in the playset, in-game UI scale set to 1.0.', 'error': 'Error: %s',
        'already': 'Crisp UI is already running.',
        'stages': ['scaling interface layout', 'upscaling interface textures', 'upscaling portraits',
                   'rendering fonts', 'final fixes'],
        'pv_vanilla': 'Now: game UI scale x%s (blurry)', 'pv_crisp': 'With Crisp UI (sharp)', 'pv_zoom': 'Magnifier x3:',
        'help_text': """Crisp UI makes the Hearts of Iron IV interface sharp.
The game's UI scale stretches a small interface and blurs it.
Crisp UI builds the interface at the size you choose, and the game runs at UI scale 1.0.

1. Close the Paradox launcher and the game.

2. UI size
   Recommended: tested sizes. "1440p - x1.4" looks as big as the in-game UI scale 1.4.
   The start value is chosen for your screen.
   Custom: choose your screen, then any size from 1.0 to 2.5 in steps of 0.05.
   It is built the same way, but not tested, so small misalignments are possible.

3. Font
   Crisp - default, sharp and slightly lighter than the original.
   Original HOI4 weight - same thickness as the game.
   System font / Font file - any font with Cyrillic and Latin letters.
   The preview shows a game button and text at real size on your screen:
   left - the game with its own UI scale (blurry), right - with Crisp UI (sharp), below - a 3x magnifier.

4. Mods
   Choose the launcher playset you play with. Crisp UI is added to it and loads after its mods.
   "Scale these mods too" also sharpens the interface of the mods in that playset.
   After you change mods in the playset, press Install again.

5. Install
   First time: 5-15 minutes. If only the font changed: about 3 minutes.
   The mod is enabled in the chosen playset and the in-game UI scale is set to 1.0.
   Start the game from the launcher.

Ironman and achievements work: only graphics and interface files are changed.

After a game or mod update this window tells you: press Install again.
To remove: disable "Crisp UI" in the launcher playset.
Mod folder: Documents/Paradox Interactive/Hearts of Iron IV/mod/crisp_ui_<size>
""",
    },
    'ru': {
        'help': 'Справка', 'language': 'Язык',
        'game_folder': 'Папка игры:', 'browse': 'Обзор', 'ui_size': 'Размер UI:',
        'font': 'Шрифт', 'f_crisp': 'Crisp (по умолчанию)', 'f_hoi4': 'Толщина как в HOI4',
        'f_system': 'Системный шрифт', 'f_file': 'Файл шрифта', 'loading': '(загрузка...)', 'none_found': '(не найдено)',
        'playset': 'Плейсет', 'scale_mods': 'Увеличить и эти моды', 'preview': 'Превью', 'install': 'Установить',
        'mods_n': 'модов: %d', 'active': 'активный', 'no_playsets': 'Плейсеты не найдены',
        'no_ui_mods': 'Нет модов интерфейса - обычный интерфейс игры.', 'ignored': '(без интерфейса, пропущены: %s)',
        'needs_gb': 'нужно ~%s ГБ', 'left': '%d%%  осталось ~%d мин',
        'm_preset': 'Рекомендуемый', 'm_custom': 'Свой', 'screen': 'Экран:', 'scale': 'Размер: x',
        'custom_note': 'не проверено: возможны мелкие смещения',
        'game_missing': 'Игра не найдена. Укажи папку игры.', 'game': 'Игра: %s',
        'not_game': 'Это не папка Hearts of Iron IV.', 'game_dialog': 'Папка Hearts of Iron IV',
        'font_dialog': 'Файл(ы) шрифта - обычный и, если есть, жирный',
        'choose_sys': 'Выбери системный шрифт.', 'choose_file': 'Выбери файл шрифта.',
        'no_fonts': 'не удалось получить список шрифтов: %s', 'no_db': 'Не удалось прочитать плейсеты лаунчера: %s',
        'out_game': 'Игра обновилась (%s -> %s). Нажми «Установить», чтобы пересобрать.',
        'out_mods': 'Обновился мод: %s. Нажми «Установить», чтобы пересобрать.',
        'rendering': 'Рисую превью...', 'prev_ready': 'Превью готово.',
        'close_launcher': 'Сначала закрой лаунчер Paradox и игру.\n\nВсё равно продолжить?',
        'done': 'Готово. %s включён, масштаб интерфейса в игре выставлен на 1.0.',
        'current': '%s уже установлен и актуален. Он включён в плейсете, масштаб интерфейса в игре - 1.0.', 'error': 'Ошибка: %s',
        'already': 'Crisp UI уже запущен.',
        'stages': ['увеличиваю разметку интерфейса', 'увеличиваю текстуры интерфейса', 'увеличиваю портреты',
                   'рисую шрифты', 'последние исправления'],
        'pv_vanilla': 'Сейчас: масштаб игры x%s (мыльно)', 'pv_crisp': 'С Crisp UI (чётко)', 'pv_zoom': 'Лупа x3:',
        'help_text': """Crisp UI делает интерфейс Hearts of Iron IV чётким.
Масштаб интерфейса в игре растягивает маленький интерфейс и размывает его.
Crisp UI собирает интерфейс сразу нужного размера, а игра работает с масштабом 1.0.

1. Закрой лаунчер Paradox и игру.

2. Размер UI
   Рекомендуемый: проверенные размеры. «1440p - x1.4» выглядит как масштаб 1.4 в игре.
   Начальное значение подобрано под твой экран.
   Свой: выбери экран, потом любой размер от 1.0 до 2.5 с шагом 0.05.
   Он собирается так же, но не проверен, поэтому возможны мелкие смещения.

3. Шрифт
   Crisp - по умолчанию, чёткий и чуть тоньше оригинала.
   Толщина как в HOI4 - как в игре.
   Системный шрифт / Файл шрифта - любой шрифт с кириллицей и латиницей.
   Превью показывает кнопку и текст из игры в реальном размере на твоём экране:
   слева - игра со своим масштабом (мыльно), справа - с Crisp UI (чётко), снизу - лупа x3.

4. Моды
   Выбери плейсет лаунчера, в который играешь. Crisp UI добавится в него и загрузится после его модов.
   «Увеличить и эти моды» делает чётким и интерфейс модов из плейсета.
   Поменял моды в плейсете - нажми «Установить» ещё раз.

5. Установка
   Первый раз: 5-15 минут. Если поменялся только шрифт: около 3 минут.
   Мод включается в выбранном плейсете, масштаб интерфейса в игре ставится на 1.0.
   Запускай игру из лаунчера.

Ironman и достижения работают: меняются только файлы графики и интерфейса.

После обновления игры или мода это окно напишет об этом: нажми «Установить» ещё раз.
Удалить: выключи «Crisp UI» в плейсете лаунчера.
Папка мода: Документы/Paradox Interactive/Hearts of Iron IV/mod/crisp_ui_<размер>
""",
    },
}


def config_path():
    base = os.environ.get('APPDATA') or os.path.expanduser('~/.config')
    return os.path.join(base, 'CrispUI', 'config.json')


def load_config():
    try:
        return json.load(open(config_path(), encoding='utf-8'))
    except Exception:
        return {}


def save_config(cfg):
    try:
        os.makedirs(os.path.dirname(config_path()), exist_ok=True)
        json.dump(cfg, open(config_path(), 'w', encoding='utf-8'), indent=1)
    except Exception:
        pass


def default_lang():
    """Russian for Russian/Ukrainian/Belarusian Windows, otherwise English."""
    try:
        if os.name == 'nt':
            import ctypes
            prim = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3ff
            return 'ru' if prim in (0x19, 0x22, 0x23) else 'en'
        import locale
        return 'ru' if (locale.getlocale()[0] or '').lower()[:2] in ('ru', 'uk', 'be') else 'en'
    except Exception:
        return 'en'


# ---------------------------------------------------------------- single instance
_LOCK = None


def single_instance():
    """True if this is the only running copy. Otherwise brings the running window to front."""
    global _LOCK
    if os.name == 'nt':
        import ctypes
        k32 = ctypes.windll.kernel32
        _LOCK = k32.CreateMutexW(None, False, 'Local\\CrispUI_HOI4_single_instance')
        if k32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
            u32 = ctypes.windll.user32
            hwnd = u32.FindWindowW(None, TITLE)
            if hwnd:
                u32.ShowWindow(hwnd, 9)  # SW_RESTORE
                u32.SetForegroundWindow(hwnd)
            return False
        return True
    import fcntl
    _LOCK = open(os.path.join(tempfile.gettempdir(), 'crispui.lock'), 'w')
    try:
        fcntl.flock(_LOCK, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def make_dpi_aware():
    """Sharp window on scaled displays (125%, 150%): without this Windows stretches a blurry bitmap."""
    if os.name != 'nt':
        return
    import ctypes
    try:
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))  # per-monitor v2
        return
    except Exception:
        pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
        return
    except Exception:
        pass
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        import crisp, common
        self.crisp, self.common = crisp, common
        self.cfg = load_config()
        self.lang = self.cfg.get('lang') or default_lang()
        self.title(TITLE)
        self.k = max(1.0, self.winfo_fpixels('1i') / 96.0)  # display scaling (125% -> 1.25)
        self.tk.call('tk', 'scaling', self.winfo_fpixels('1i') / 72.0)
        self.geometry('%dx%d' % (820 * self.k, 780 * self.k))
        self.minsize(int(700 * self.k), int(540 * self.k))
        try:
            ico = os.path.join(HERE, 'icon.png')
            if os.path.exists(ico):
                self._icon = tk.PhotoImage(file=ico)
                self.iconphoto(True, self._icon)
        except Exception:
            pass
        self.q = queue.Queue()
        self.busy = self.installing = False
        self.sysfonts = {}
        self.loglines = []
        self.preview_img = None
        # state survives a language switch
        self.game = tk.StringVar(value=common.GAME or '')
        sh = self.winfo_screenheight()
        self.mode = tk.StringVar(value='preset')
        self.preset = tk.StringVar(value=crisp.preset_for(sh))
        self.screen = tk.StringVar(value=min(crisp.SCREENS, key=lambda x: abs(x[1] - sh))[0])
        self.custom = tk.StringVar(value='%.2f' % crisp.recommended_scale(sh))
        self.font = tk.StringVar(value='crisp')
        self.sysfont = tk.StringVar(value='')
        self.fontfile = tk.StringVar()
        self.playset_var = tk.StringVar()
        self.use_playset = tk.BooleanVar(value=True)
        self.playset_id, self.playset, self.playset_name = None, [], ''

        self.build_ui()
        threading.Thread(target=self.load_fonts, daemon=True).start()
        self.after(100, self.pump)
        if not common.GAME:
            self.say(self.t('game_missing'))
        else:
            self.say(self.t('game') % common.GAME)
            self.after(300, self.preview)
        for v in (self.mode, self.preset, self.custom):
            v.trace_add('write', lambda *a: self.on_scale())
        self.use_playset.trace_add('write', lambda *a: self.update_size())
        self.font.trace_add('write', lambda *a: self.auto_preview())
        self.sysfont.trace_add('write', lambda *a: self.font.get() == 'system' and self.auto_preview())

    def t(self, key):
        return STR[self.lang].get(key) or STR['en'][key]

    def build_ui(self):
        import preview
        preview.LABELS = {'vanilla': self.t('pv_vanilla'), 'crisp': self.t('pv_crisp'), 'zoom': self.t('pv_zoom')}
        menu = tk.Menu(self)
        menu.add_command(label=self.t('help'), command=self.show_help)
        lm = tk.Menu(menu, tearoff=0)
        self.lang_var = tk.StringVar(value=self.lang)
        lm.add_radiobutton(label='English', variable=self.lang_var, value='en', command=self.switch_lang)
        lm.add_radiobutton(label='Русский', variable=self.lang_var, value='ru', command=self.switch_lang)
        menu.add_cascade(label='Language / Язык', menu=lm)
        self.config(menu=menu)
        pad = dict(padx=10, pady=4)
        w = int(16 if self.lang == 'ru' else 14)

        f = self.frame = ttk.Frame(self)
        f.pack(fill='both', expand=True)

        r = ttk.Frame(f); r.pack(fill='x', **pad)
        ttk.Label(r, text=self.t('game_folder'), width=w).pack(side='left')
        ttk.Entry(r, textvariable=self.game).pack(side='left', fill='x', expand=True)
        ttk.Button(r, text=self.t('browse'), command=self.pick_game).pack(side='left', padx=4)

        box = ttk.LabelFrame(f, text=self.t('ui_size').rstrip(':')); box.pack(fill='x', **pad)
        r = ttk.Frame(box); r.pack(fill='x', padx=8, pady=(4, 2))
        ttk.Radiobutton(r, text=self.t('m_preset'), variable=self.mode, value='preset', width=w).pack(side='left')
        self.preset_box = ttk.Combobox(r, textvariable=self.preset, values=[p[0] for p in self.crisp.PRESETS],
                                       state='readonly', width=18)
        self.preset_box.pack(side='left')
        r = ttk.Frame(box); r.pack(fill='x', padx=8, pady=(2, 6))
        ttk.Radiobutton(r, text=self.t('m_custom'), variable=self.mode, value='custom', width=w).pack(side='left')
        ttk.Label(r, text=self.t('screen')).pack(side='left')
        self.screen_box = sb = ttk.Combobox(r, textvariable=self.screen, values=[x[0] for x in self.crisp.SCREENS],
                          state='readonly', width=26)
        sb.pack(side='left', padx=(4, 12))
        sb.bind('<<ComboboxSelected>>', lambda e: self.on_screen())
        ttk.Label(r, text=self.t('scale')).pack(side='left')
        self.spin = ttk.Spinbox(r, textvariable=self.custom, values=self.crisp.SCALE_VALUES, state='readonly', width=6,
                                wrap=False)
        self.spin.pack(side='left', padx=(2, 10))
        self.scale_note = ttk.Label(r, text='', foreground='#b06000')
        self.scale_note.pack(side='left')
        self.update_mode_state()

        box = ttk.LabelFrame(f, text=self.t('font')); box.pack(fill='x', **pad)
        ttk.Radiobutton(box, text=self.t('f_crisp'), variable=self.font, value='crisp').pack(anchor='w', padx=8)
        ttk.Radiobutton(box, text=self.t('f_hoi4'), variable=self.font, value='hoi4').pack(anchor='w', padx=8)
        r = ttk.Frame(box); r.pack(fill='x', padx=8)
        ttk.Radiobutton(r, text=self.t('f_system'), variable=self.font, value='system').pack(side='left')
        self.sysbox = ttk.Combobox(r, textvariable=self.sysfont, state='readonly', width=40,
                                   values=list(self.sysfonts))
        self.sysbox.pack(side='left', padx=4)
        self.sysbox.bind('<<ComboboxSelected>>', lambda e: self.font.set('system'))
        if not self.sysfonts:
            self.sysfont.set(self.t('loading'))
        r = ttk.Frame(box); r.pack(fill='x', padx=8, pady=(0, 6))
        ttk.Radiobutton(r, text=self.t('f_file'), variable=self.font, value='file').pack(side='left')
        ttk.Entry(r, textvariable=self.fontfile).pack(side='left', fill='x', expand=True, padx=4)
        ttk.Button(r, text=self.t('browse'), command=self.pick_font).pack(side='left')

        box = ttk.LabelFrame(f, text=self.t('playset')); box.pack(fill='x', **pad)
        r = ttk.Frame(box); r.pack(fill='x', padx=8, pady=(4, 0))
        self.playset_box = ttk.Combobox(r, textvariable=self.playset_var, state='readonly', width=46)
        self.playset_box.pack(side='left')
        self.playset_box.bind('<<ComboboxSelected>>', lambda e: self.show_playset())
        ttk.Checkbutton(r, text=self.t('scale_mods'), variable=self.use_playset).pack(side='left', padx=10)
        self.playset_lbl = ttk.Label(box, text='', foreground='#666', wraplength=int(760 * self.k))
        self.playset_lbl.pack(anchor='w', padx=8, pady=(2, 6))

        r = ttk.Frame(f); r.pack(fill='x', **pad)
        self.b_prev = ttk.Button(r, text=self.t('preview'), command=self.preview)
        self.b_prev.pack(side='left')
        self.b_inst = ttk.Button(r, text=self.t('install'), command=self.install)
        self.b_inst.pack(side='left', padx=8)
        self.size_lbl = ttk.Label(r, text='', foreground='#666')
        self.size_lbl.pack(side='left', padx=6)
        self.status = ttk.Label(r, text='')
        self.status.pack(side='left', padx=10)
        r = ttk.Frame(f); r.pack(fill='x', **pad)
        self.pbar = ttk.Progressbar(r, maximum=1000)
        self.pbar.pack(side='left', fill='x', expand=True)
        self.eta = ttk.Label(r, text='', width=24)
        self.eta.pack(side='left', padx=8)

        self.canvas = tk.Label(f, background='#20262c', height=8)
        self.canvas.pack(fill='x', **pad)
        self.log = tk.Text(f, height=10, wrap='word', state='disabled', background='#f6f6f6')
        self.log.pack(fill='both', expand=True, **pad)
        if self.loglines:
            self.log.configure(state='normal')
            self.log.insert('end', '\n'.join(self.loglines) + '\n')
            self.log.see('end')
            self.log.configure(state='disabled')
        if self.busy:
            for b in (self.b_prev, self.b_inst):
                b.state(['disabled'])

        self.refresh_playset()
        self.update_scale_note()

    def switch_lang(self):
        if self.lang_var.get() == self.lang:
            return
        self.lang = self.lang_var.get()
        self.cfg['lang'] = self.lang
        save_config(self.cfg)
        self.frame.destroy()
        self.build_ui()  # refresh_playset() keeps the chosen playset by id
        if not self.busy:
            self.auto_preview()

    def show_help(self):
        w = tk.Toplevel(self)
        w.title(self.t('help'))
        t = tk.Text(w, wrap='word', width=100, height=36, padx=10, pady=10)
        t.insert('1.0', self.t('help_text'))
        t.configure(state='disabled')
        t.pack(fill='both', expand=True)

    # ---------------- helpers
    def say(self, msg):
        self.q.put(('log', msg))

    def pump(self):
        try:
            while True:
                kind, val = self.q.get_nowait()
                if kind == 'log':
                    m = re.match(r'\[(\d)/5\]', val)
                    if m:  # build stage: translated, and shown next to the buttons
                        val = '[%s/5] %s' % (m.group(1), self.t('stages')[int(m.group(1)) - 1])
                        self.status.configure(text=val)
                    elif not self.installing:  # during a build only the stage is shown there
                        self.status.configure(text=val[:60])
                    self.loglines.append(val)
                    self.log.configure(state='normal')
                    self.log.insert('end', val + '\n')
                    self.log.see('end')
                    self.log.configure(state='disabled')
                elif kind == 'img':
                    self.preview_img = val
                    self.canvas.configure(image=val, height=val.height())
                    self.canvas.image = val
                elif kind == 'fonts':
                    self.sysfonts = val
                    self.sysbox.configure(values=list(val))
                    self.sysfont.set(next(iter(val), self.t('none_found')))
                elif kind == 'prog':
                    frac, start = val
                    self.pbar['value'] = int(frac * 1000)
                    el = time.time() - start
                    if frac > 0.03:
                        left = el / frac - el
                        self.eta.configure(text=self.t('left') % (frac * 100, left // 60 + 1))
                    else:
                        self.eta.configure(text='%d%%' % (frac * 100))
                elif kind == 'size':
                    self.size_lbl.configure(text=val)
                elif kind == 'done':
                    self.busy = self.installing = False
                    for b in (self.b_prev, self.b_inst):
                        b.state(['!disabled'])
                    if val:
                        messagebox.showinfo('Crisp UI', val)
        except queue.Empty:
            pass
        self.after(100, self.pump)

    def pick_game(self):
        d = filedialog.askdirectory(title=self.t('game_dialog'))
        if d:
            self.game.set(d)
            self.apply_game()

    def apply_game(self):
        g = self.game.get().strip()
        if not self.common.is_game(g):
            messagebox.showerror('Crisp UI', self.t('not_game'))
            return False
        os.environ['HOI4_GAME'] = g
        self.common.GAME = g
        self.common._INDEX = None
        return True

    def pick_font(self):
        p = filedialog.askopenfilenames(title=self.t('font_dialog'), filetypes=[('Fonts', '*.ttf *.otf')])
        if p:
            self.fontfile.set(';'.join(p))
            self.font.set('file')

    def load_fonts(self):
        try:
            self.q.put(('fonts', scan_system_fonts()))
        except Exception as ex:
            self.say(self.t('no_fonts') % ex)

    def refresh_playset(self):
        try:
            sets = self.crisp.list_playsets()
        except Exception as ex:
            self.say(self.t('no_db') % ex)
            sets = []
        self.playsets, self._pid_by_label = {}, {}
        labels = []
        prev_pid = self.playset_id
        for pid, name, active in sets:
            mods = self.crisp.playset_mods(pid)
            label = '%s  (%s)%s' % (name, self.t('mods_n') % len(mods), '  - ' + self.t('active') if active else '')
            self.playsets[label] = (pid, mods)
            self._pid_by_label[label] = pid
            labels.append(label)
        self.playset_box.configure(values=labels)
        keep = next((l for l in labels if self._pid_by_label[l] == prev_pid), None) if prev_pid else None
        if keep or labels:
            self.playset_var.set(keep or labels[0])
        else:
            self.playset_var.set(self.t('no_playsets'))
        self.show_playset()

    def show_playset(self):
        pid, mods = self.playsets.get(self.playset_var.get(), (None, []))
        self.playset_id, self.playset = pid, mods
        self.playset_name = next((n for i, n, a in self.crisp.list_playsets() if i == pid), '') if pid else ''
        ui = [(n, d) for n, d in mods if self.crisp.mod_has_ui(d)]
        other = [n for n, d in mods if not self.crisp.mod_has_ui(d)]
        txt = ', '.join(n for n, d in ui) if ui else self.t('no_ui_mods')
        if other:
            txt += '   ' + self.t('ignored') % ', '.join(other)
        self.playset_lbl.configure(text=txt)
        self.playset = ui
        self.update_size()
        self.check_outdated()

    def check_outdated(self):
        """Tell the user when the game or a mod was updated after the last build."""
        mods = [d for n, d in self.playset] if self.use_playset.get() else []
        tag = self.playset_name if mods else ''
        F = self.scale()
        if F is None:
            return
        r = self.crisp.outdated_info(os.path.join(self.common.mod_root(), self.crisp.mod_name(F, tag)))
        if r and r[0] == 'game':
            self.say(self.t('out_game') % r[1:])
        elif r:
            self.say(self.t('out_mods') % r[1])

    def update_size(self):
        mods = [d for n, d in self.playset] if self.use_playset.get() else []
        F = self.scale()
        if F is None:
            return

        def work():
            self.q.put(('size', self.t('needs_gb') % self.crisp.estimate_gb(F, mods)))
        threading.Thread(target=work, daemon=True).start()

    def scale(self):
        """Chosen factor: a tested preset or the custom size (both come from fixed lists, nothing to parse)."""
        if self.mode.get() == 'custom':
            return float(self.custom.get())
        return dict(self.crisp.PRESETS)[self.preset.get()]

    def on_screen(self):
        h = dict(self.crisp.SCREENS)[self.screen.get()]
        self.custom.set('%.2f' % self.crisp.recommended_scale(h))

    def update_mode_state(self):
        """Only the controls of the chosen mode can be changed."""
        custom = self.mode.get() == 'custom'
        self.preset_box.configure(state='disabled' if custom else 'readonly')
        self.screen_box.configure(state='readonly' if custom else 'disabled')
        self.spin.configure(state='readonly' if custom else 'disabled')

    def on_scale(self):
        self.update_mode_state()
        self.update_scale_note()
        self.auto_preview()
        self.update_size()
        self.check_outdated()

    def update_scale_note(self):
        custom = self.mode.get() == 'custom' and not self.crisp.is_preset(self.scale())
        self.scale_note.configure(text=self.t('custom_note') if custom else '')

    def scale_or_warn(self, quiet=False):
        return self.scale()

    def font_choice(self):
        m = self.font.get()
        if m in ('crisp', 'hoi4'):
            return m, None
        if m == 'system':
            files = self.sysfonts.get(self.sysfont.get())
            if not files:
                raise ValueError(self.t('choose_sys'))
            return 'custom', files
        files = [p for p in self.fontfile.get().split(';') if p.strip()]
        if not files or not all(os.path.exists(p) for p in files):
            raise ValueError(self.t('choose_file'))
        return 'custom', files

    def run_bg(self, fn):
        if self.busy:
            return
        self.busy = True
        for b in (self.b_prev, self.b_inst):
            b.state(['disabled'])

        def wrap():
            msg = None
            try:
                msg = fn()
            except Exception as ex:
                self.say('ERROR: %s' % ex)
                self.say(traceback.format_exc())
                msg = self.t('error') % ex
            self.q.put(('done', msg))
        threading.Thread(target=wrap, daemon=True).start()

    # ---------------- actions
    def auto_preview(self):
        if getattr(self, '_pv', None):
            self.after_cancel(self._pv)
        self._pv = self.after(400, lambda: (not self.busy) and self.preview(quiet=True))

    def preview(self, quiet=False):
        if not self.apply_game():
            return
        try:
            mode, files = self.font_choice()
        except ValueError as ex:
            if not quiet:
                messagebox.showwarning('Crisp UI', str(ex))
            return
        F = self.scale_or_warn(quiet)
        if F is None:
            return

        def work():
            import fontgen, preview
            from PIL import ImageTk
            self.say(self.t('rendering'))
            fontgen.configure(mode, files)
            tmp = tempfile.mkdtemp(prefix='crispui_')
            fontgen.run(F, tmp, only=preview.FONTS, log=lambda m: None)
            img = preview.make(self.common, tmp, F, width=int(780 * self.k))
            self.q.put(('img', ImageTk.PhotoImage(img)))
            self.say(self.t('prev_ready'))
        self.run_bg(work)

    def install(self):
        if not self.apply_game():
            return
        try:
            mode, files = self.font_choice()
        except ValueError as ex:
            messagebox.showwarning('Crisp UI', str(ex))
            return
        if self.crisp.launcher_running():
            if not messagebox.askokcancel('Crisp UI', self.t('close_launcher')):
                return
        F = self.scale_or_warn()
        if F is None:
            return
        mods = [d for n, d in self.playset] if self.use_playset.get() else []
        tag = self.playset_name if mods else ''  # each modded playset gets its own build
        out = os.path.join(self.common.mod_root(), self.crisp.mod_name(F, tag))
        fonts_only = self.crisp.same_build(out, F, mods)  # only the font changed -> 3 min instead of 10
        current = self.crisp.is_current(out, F, mods, mode, files)  # nothing changed -> just enable it

        self.installing = True

        def work():
            start = time.time()
            self.crisp.build(F, out, mode, files, mods, None, True, log=self.say, fonts_only=fonts_only,
                             progress=lambda x: self.q.put(('prog', (x, start))),
                             playset_id=self.playset_id, tag=tag)
            return self.t('current' if current else 'done') % self.crisp.display_name(F, tag)
        self.run_bg(work)


def selftest(out_png):
    """Headless check of the frozen build: render fonts + preview without a window."""
    import crisp, common, fontgen, preview
    fontgen.configure('crisp')
    tmp = tempfile.mkdtemp(prefix='crispui_')
    fontgen.run(1.4, tmp, only=preview.FONTS, log=lambda m: None)
    img = preview.make(common, tmp, 1.4)
    # the window itself: both languages, both size modes (a crash here must fail the self-test)
    saved = load_config()
    try:
        app = App()
        for lang in ('en', 'ru'):
            app.lang_var.set(lang)
            app.switch_lang()
            app.mode.set('custom')
            app.screen.set(crisp.SCREENS[1][0])
            app.on_screen()
            assert app.scale() == crisp.recommended_scale(crisp.SCREENS[1][1])
            app.mode.set('preset')
            assert crisp.is_preset(app.scale())
            app.update()
        app.destroy()
    finally:
        save_config(saved)  # don't change the user's language choice
    img.save(out_png)  # written only when everything above worked
    name, mods = crisp.active_playset()
    print('ok game=%s playset=%s mods=%d fonts=%d' % (common.GAME, name, len(mods), len(scan_system_fonts())))


def main():
    import multiprocessing
    multiprocessing.freeze_support()
    if '--selftest' in sys.argv:
        selftest(sys.argv[sys.argv.index('--selftest') + 1])
        return
    if '--install' in sys.argv:  # headless install, used for testing the packaged exe
        import crisp
        F = float(sys.argv[sys.argv.index('--install') + 1])
        want = sys.argv[sys.argv.index('--playset') + 1] if '--playset' in sys.argv else None
        sets = crisp.list_playsets()
        pid, pname = next(((i, n) for i, n, a in sets if (n == want if want else a)), (None, ''))
        mods = [d for n, d in crisp.playset_mods(pid) if crisp.mod_has_ui(d)]
        tag = pname if mods else ''
        out = os.path.join(crisp.common.mod_root(), crisp.mod_name(F, tag))
        crisp.build(F, out, 'crisp', None, mods, None, True, fonts_only=crisp.same_build(out, F, mods),
                    playset_id=pid, tag=tag)
        return
    make_dpi_aware()
    if not single_instance():
        return
    App().mainloop()


if __name__ == '__main__':
    main()
