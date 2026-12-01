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


from i18n import STR, LANGS  # noqa: E402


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
    """The system language when it is translated, otherwise English."""
    try:
        if os.name == 'nt':
            import ctypes
            prim = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3ff
            return next((code for code, _, ids in LANGS if prim in ids), 'en')
        import locale
        loc = (locale.getlocale()[0] or '').lower()[:2]
        return 'ru' if loc == 'be' else loc if loc in STR else 'en'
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


class RoundButton(tk.Canvas):
    """A flat button with round corners and a hover colour (tk has none)."""

    def __init__(self, parent, text, command, bg, hover, off, fg='white', font=None, height=44, radius=10):
        super().__init__(parent, height=height, bg=parent['bg'], highlightthickness=0, bd=0, cursor='hand2')
        self.text, self.command, self.font, self.fg, self.radius = text, command, font, fg, radius
        self.colors = dict(normal=bg, hover=hover, off=off)
        self.enabled, self.inside = True, False
        self.bind('<Configure>', lambda e: self.draw())
        self.bind('<Enter>', lambda e: self.hover(True))
        self.bind('<Leave>', lambda e: self.hover(False))
        self.bind('<ButtonRelease-1>', lambda e: self.enabled and self.inside and self.command())

    def hover(self, inside):
        self.inside = inside
        self.draw()

    def enable(self, on):
        self.enabled = on
        self.configure(cursor='hand2' if on else 'arrow')
        self.draw()

    def draw(self):
        w, h, r = self.winfo_width(), self.winfo_height(), self.radius
        c = self.colors['off' if not self.enabled else 'hover' if self.inside else 'normal']
        self.delete('all')
        for x0, y0 in ((0, 0), (w - 2 * r, 0), (0, h - 2 * r), (w - 2 * r, h - 2 * r)):
            self.create_oval(x0, y0, x0 + 2 * r, y0 + 2 * r, fill=c, outline=c)
        self.create_rectangle(r, 0, w - r, h, fill=c, outline=c)
        self.create_rectangle(0, r, w, h - r, fill=c, outline=c)
        self.create_text(w // 2, h // 2, text=self.text, fill=self.fg if self.enabled else '#b7c4bb', font=self.font)


class App(tk.Tk):
    SIDE, DARK, BAR, CARD = '#1b2027', '#12161b', '#0e1216', '#181c20'  # CARD = background of the preview image
    FIELD, LINE = '#262d37', '#323b47'
    FG, MUT, ACC, ACC_ON, LINK, WARN = '#e6e8eb', '#8b95a1', '#2ea043', '#3fb950', '#6cb6ff', '#d29922'

    def __init__(self):
        super().__init__()
        import crisp, common
        self.crisp, self.common = crisp, common
        self.cfg = load_config()
        self.lang = self.cfg.get('lang') if self.cfg.get('lang') in STR else default_lang()
        self.title(TITLE)
        self.k = max(1.0, self.winfo_fpixels('1i') / 96.0)  # display scaling (125% -> 1.25)
        self.tk.call('tk', 'scaling', self.winfo_fpixels('1i') / 72.0)
        self.geometry('%dx%d' % (1080 * self.k, 740 * self.k))
        self.minsize(int(960 * self.k), int(710 * self.k))
        self.ff = 'Segoe UI' if os.name == 'nt' else 'TkDefaultFont'
        try:
            ico = os.path.join(HERE, 'icon.png')
            if os.path.exists(ico):
                self._icon = tk.PhotoImage(file=ico)
                self.iconphoto(True, self._icon)
        except Exception:
            pass
        self.theme()
        self.q = queue.Queue()
        self.busy = self.installing = False
        self.pv_cache = {}
        self.sysfonts = {}
        self.loglines = []
        self.preview_img = None
        self.size_txt = ''
        self.notice_txt = ''
        self.log_open = False
        # state survives a language switch
        self.game = tk.StringVar(value=common.GAME or '')
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.mode = tk.StringVar(value='preset')
        self.custom_on = tk.BooleanVar(value=False)
        self.preset = tk.StringVar(value=crisp.preset_for(sh))
        self.scr_w = tk.StringVar(value=str(sw))
        self.scr_h = tk.StringVar(value=str(sh))
        self.screen = tk.StringVar(value=self.screen_label(sw, sh))
        self.custom = tk.StringVar(value='%.2f' % crisp.recommended_scale(sh))
        self.font = tk.StringVar(value='crisp')
        self.font_label = tk.StringVar()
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
        self.custom_on.trace_add('write', lambda *a: self.mode.set('custom' if self.custom_on.get() else 'preset'))
        self.scr_h.trace_add('write', lambda *a: self.on_screen())
        self.scr_w.trace_add('write', lambda *a: self.on_screen())
        self.use_playset.trace_add('write', lambda *a: self.update_size())
        self.font.trace_add('write', lambda *a: self.auto_preview())
        self.sysfont.trace_add('write', lambda *a: self.font.get() == 'system' and self.auto_preview())

    def t(self, key):
        return STR[self.lang].get(key) or STR['en'][key]

    def theme(self):
        """Dark fields for the ttk widgets (the native Windows theme can't be recoloured)."""
        st = ttk.Style(self)
        st.theme_use('clam')
        F, L, FG = self.FIELD, self.LINE, self.FG
        for w in ('TCombobox', 'TEntry', 'TSpinbox'):
            st.configure(w, fieldbackground=F, background=F, foreground=FG, bordercolor=L, lightcolor=F, darkcolor=F,
                         arrowcolor=FG, insertcolor=FG, selectbackground=F, selectforeground=FG, padding=4, arrowsize=14)
            st.map(w, fieldbackground=[('disabled', self.SIDE), ('readonly', F)],
                   foreground=[('disabled', '#5d6772'), ('readonly', FG)],
                   bordercolor=[('focus', self.LINK)], lightcolor=[('focus', F)],
                   background=[('active', L), ('pressed', L)],
                   selectbackground=[('readonly', F)], selectforeground=[('readonly', FG)])
        st.configure('TProgressbar', troughcolor=F, background=self.ACC_ON, bordercolor=F, lightcolor=self.ACC_ON,
                     darkcolor=self.ACC_ON, thickness=6)
        for k, v in (('background', F), ('foreground', FG), ('selectBackground', self.ACC), ('selectForeground', 'white')):
            self.option_add('*TCombobox*Listbox.' + k, v)
        self.option_add('*TCombobox*Listbox.font', (self.ff, 10))

    def px(self, n):
        return int(n * self.k)

    # ---------------- window
    def build_ui(self):
        import preview
        preview.LABELS = {'vanilla': self.t('pv_vanilla'), 'crisp': self.t('pv_crisp'), 'zoom': self.t('pv_zoom')}
        preview.LABEL_TTF = None
        preview.set_language(self.lang)
        if self.lang == 'zh':  # the bundled label font has no Chinese
            fd = system_font_dirs()[0]
            pair = [os.path.join(fd, n) for n in ('msyhbd.ttc', 'msyh.ttc')]
            if all(os.path.exists(p) for p in pair):
                preview.LABEL_TTF = pair
            else:
                preview.LABELS = {k2: STR['en']['pv_' + k2] for k2 in ('vanilla', 'crisp', 'zoom')}
        px, ff = self.px, self.ff
        SIDE, DARK, FG, MUT = self.SIDE, self.DARK, self.FG, self.MUT
        f = self.frame = tk.Frame(self, bg=DARK)
        f.pack(fill='both', expand=True)

        # ---- left: the three choices and the one button
        s = tk.Frame(f, bg=SIDE, width=px(350))
        s.pack(side='left', fill='y')
        s.pack_propagate(False)
        X = px(22)
        tk.Label(s, text='Crisp UI', font=(ff, 18, 'bold'), bg=SIDE, fg=FG).pack(anchor='w', padx=X, pady=(px(18), 0))
        tk.Label(s, text='Hearts of Iron IV', font=(ff, 10), bg=SIDE, fg=MUT).pack(anchor='w', padx=X)
        tk.Frame(s, bg=self.LINE, height=1).pack(fill='x', padx=X, pady=(px(14), 0))

        def section(key):
            tk.Label(s, text=self.t(key).upper(), font=(ff, 8, 'bold'), bg=SIDE, fg=MUT).pack(
                anchor='w', padx=X, pady=(px(16), px(5)))

        def check(parent, key, var):
            c = tk.Checkbutton(parent, text=self.t(key), variable=var, font=(ff, 9), bg=SIDE, fg=FG,
                               activebackground=SIDE, activeforeground=FG, selectcolor=self.FIELD, bd=0,
                               highlightthickness=0, cursor='hand2')
            return c

        section('size')
        self.preset_box = ttk.Combobox(s, textvariable=self.preset, values=[p[0] for p in self.crisp.PRESETS],
                                       state='readonly', font=(ff, 10))
        self.preset_box.pack(fill='x', padx=X)
        check(s, 'custom', self.custom_on).pack(anchor='w', padx=X - 3, pady=(px(4), 0))
        self.custom_holder = tk.Frame(s, bg=SIDE)  # keeps the place of the custom rows in the column
        self.custom_holder.pack(fill='x', padx=X)
        c = self.custom_box = tk.Frame(self.custom_holder, bg=SIDE)
        digits = (self.register(lambda v: v == '' or (v.isdigit() and len(v) <= 5)), '%P')
        tk.Label(c, text=self.t('screen'), font=(ff, 9), bg=SIDE, fg=FG).pack(anchor='w', pady=(px(4), px(2)))
        self.screen_box = ttk.Combobox(c, textvariable=self.screen, values=[x[0] for x in self.crisp.SCREENS],
                                       state='readonly', font=(ff, 10))
        self.screen_box.pack(fill='x')
        self.screen_box.bind('<<ComboboxSelected>>', lambda e: self.pick_screen())
        r = tk.Frame(c, bg=SIDE); r.pack(fill='x', pady=(px(6), 0))
        tk.Label(r, text=self.t('own_res'), font=(ff, 9), bg=SIDE, fg=MUT).pack(side='left')
        ttk.Entry(r, textvariable=self.scr_h, width=6, justify='center', validate='key',
                  validatecommand=digits, font=(ff, 10)).pack(side='right')
        tk.Label(r, text='×', font=(ff, 10), bg=SIDE, fg=MUT).pack(side='right', padx=px(4))
        ttk.Entry(r, textvariable=self.scr_w, width=6, justify='center', validate='key',
                  validatecommand=digits, font=(ff, 10)).pack(side='right')
        r = tk.Frame(c, bg=SIDE); r.pack(fill='x', pady=(px(6), 0))
        tk.Label(r, text=self.t('scale'), font=(ff, 9), bg=SIDE, fg=FG).pack(side='left')
        self.spin = ttk.Spinbox(r, textvariable=self.custom, values=self.crisp.SCALE_VALUES, state='readonly',
                                width=6, wrap=False, justify='center', font=(ff, 10))
        self.spin.pack(side='right')
        tk.Label(r, text='x', font=(ff, 10), bg=SIDE, fg=MUT).pack(side='right', padx=px(4))
        self.scale_note = tk.Label(c, text='', font=(ff, 8), bg=SIDE, fg=self.WARN, wraplength=px(300), justify='left')
        self.scale_note.pack(anchor='w', pady=(px(3), 0))

        section('font')
        self.font_keys = ['crisp', 'hoi4', 'system', 'file']
        labels = [self.t('f_' + k2) for k2 in self.font_keys]
        self.font_label.set(labels[self.font_keys.index(self.font.get())])
        self.font_box = ttk.Combobox(s, textvariable=self.font_label, values=labels, state='readonly', font=(ff, 10))
        self.font_box.pack(fill='x', padx=X)
        self.font_box.bind('<<ComboboxSelected>>', lambda e: self.on_font())
        self.font_holder = tk.Frame(s, bg=SIDE)
        self.font_holder.pack(fill='x', padx=X)
        self.sysbox = ttk.Combobox(self.font_holder, textvariable=self.sysfont, state='readonly',
                                   values=list(self.sysfonts), font=(ff, 10))
        if not self.sysfonts:
            self.sysfont.set(self.t('loading'))
        self.file_lbl = tk.Label(self.font_holder, text='', font=(ff, 9), bg=SIDE, fg=self.LINK, cursor='hand2',
                                 anchor='w')
        self.file_lbl.bind('<Button-1>', lambda e: self.pick_font())

        section('playset')
        self.playset_box = ttk.Combobox(s, textvariable=self.playset_var, state='readonly', font=(ff, 10))
        self.playset_box.pack(fill='x', padx=X)
        self.playset_box.bind('<<ComboboxSelected>>', lambda e: self.show_playset())
        check(s, 'scale_mods', self.use_playset).pack(anchor='w', padx=X - 3, pady=(px(4), 0))
        self.playset_lbl = tk.Label(s, text='', font=(ff, 8), bg=SIDE, fg=MUT, wraplength=px(306), justify='left')
        self.playset_lbl.pack(anchor='w', padx=X)

        bot = tk.Frame(s, bg=SIDE)
        bot.pack(side='bottom', fill='x', padx=X, pady=px(14))
        self.notice = tk.Label(bot, text='', font=(ff, 9), bg=SIDE, fg=self.WARN, wraplength=px(306), justify='left')
        self.b_inst = RoundButton(bot, self.t('install'), self.install, self.ACC, self.ACC_ON, '#2f4a37',
                                  font=(ff, 12, 'bold'), height=px(46), radius=px(9))
        self.b_inst.pack(fill='x')
        self.pbar = ttk.Progressbar(bot, maximum=1000)
        self.info = tk.Label(bot, text='', font=(ff, 9), bg=SIDE, fg=MUT)
        self.info.pack(pady=(px(6), 0))
        tk.Label(bot, text=self.t('safe'), font=(ff, 9), bg=SIDE, fg=MUT).pack()
        links = tk.Frame(bot, bg=SIDE)
        links.pack(pady=(px(10), 0))

        def link(text, cmd):
            if links.winfo_children():
                tk.Label(links, text='·', font=(ff, 9), bg=SIDE, fg=MUT).pack(side='left', padx=px(5))
            l = tk.Label(links, text=text, font=(ff, 9), bg=SIDE, fg=self.LINK, cursor='hand2')
            l.pack(side='left')
            l.bind('<Button-1>', cmd)

        link(self.t('help'), lambda e: self.show_help())
        link(dict((c2, n) for c2, n, _ in LANGS)[self.lang] + ' ▾', self.lang_menu)
        link(self.t('game_folder'), lambda e: self.pick_game())
        self.lang_var = tk.StringVar(value=self.lang)

        # ---- right: what you get
        r = tk.Frame(f, bg=DARK)
        r.pack(side='left', fill='both', expand=True)
        bar = tk.Frame(r, bg=self.BAR)
        bar.pack(side='bottom', fill='x')
        self.status = tk.Label(bar, text='', font=(ff, 9), bg=self.BAR, fg=MUT, anchor='w', pady=px(7))
        self.status.pack(side='left', padx=px(12))
        self.log_btn = tk.Label(bar, text='', font=(ff, 9), bg=self.BAR, fg=MUT, cursor='hand2')
        self.log_btn.pack(side='right', padx=px(12))
        self.log_btn.bind('<Button-1>', lambda e: self.toggle_log())
        self.log = tk.Text(r, height=9, wrap='word', state='disabled', background=self.BAR, foreground='#aab4bf',
                           bd=0, padx=px(10), pady=px(6), font=(ff, 9))
        tk.Label(r, text=self.t('pv_title'), font=(ff, 12, 'bold'), bg=DARK, fg=FG).pack(
            anchor='w', padx=px(22), pady=(px(20), px(10)))
        card = tk.Frame(r, bg=self.CARD, highlightbackground=self.LINE, highlightthickness=1)
        card.pack(anchor='nw', padx=px(22))
        self.canvas = tk.Label(card, background=self.CARD, bd=0, fg=MUT, font=(ff, 10), text=self.t('rendering'),
                               width=60, height=12)
        self.canvas.pack(padx=px(6), pady=px(6))
        if self.preview_img:
            self.canvas.configure(image=self.preview_img, width=0, height=0)
        if self.loglines:
            self.log.configure(state='normal')
            self.log.insert('end', '\n'.join(self.loglines) + '\n')
            self.log.see('end')
            self.log.configure(state='disabled')
            self.status.configure(text=self.loglines[-1][:90])
        self.show_log()
        self.set_busy(self.busy)
        self.update_mode_state()
        self.update_font_rows()
        self.refresh_playset()
        self.update_scale_note()
        self.show_info()
        self.show_notice()

    def lang_menu(self, e):
        m = tk.Menu(self, tearoff=0)
        for code, name, _ in LANGS:
            m.add_radiobutton(label=name, variable=self.lang_var, value=code, command=self.switch_lang)
        m.tk_popup(e.x_root, e.y_root)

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
        w.configure(bg=self.SIDE)
        t = tk.Text(w, wrap='word', width=100, height=24, padx=18, pady=14, font=(self.ff, 10), bd=0,
                    bg=self.SIDE, fg=self.FG, spacing1=2)
        t.insert('1.0', self.t('help_text'))
        t.configure(state='disabled')
        t.pack(fill='both', expand=True)

    def toggle_log(self):
        self.log_open = not self.log_open
        self.show_log()

    def show_log(self):
        self.log_btn.configure(text=self.t('log') + (' ▾' if self.log_open else ' ▴'))
        if self.log_open:
            self.log.pack(side='bottom', fill='x')
            self.log.see('end')
        else:
            self.log.pack_forget()

    def set_busy(self, busy):
        self.b_inst.enable(not busy)

    def show_info(self):
        """Under the button: disk space and time, or the progress bar while installing."""
        if self.installing:
            self.pbar.pack(fill='x', pady=(self.px(8), 0), before=self.info)
        else:
            self.pbar.pack_forget()
            self.pbar['value'] = 0
            self.info.configure(text='  ·  '.join(x for x in (self.size_txt, self.t('time')) if x))

    # ---------------- helpers
    def say(self, msg):
        self.q.put(('log', msg))

    def pump(self):
        try:
            while True:
                kind, val = self.q.get_nowait()
                if kind == 'log':
                    m = re.match(r'\[(\d)/5\]', val)
                    if m:  # build stage: translated
                        val = '[%s/5] %s' % (m.group(1), self.t('stages')[int(m.group(1)) - 1])
                        self.status.configure(text=val)
                    elif not self.installing:  # during a build only the stage is shown there
                        self.status.configure(text=val.split('\n')[0][:90])
                    self.loglines.append(val)
                    self.log.configure(state='normal')
                    self.log.insert('end', val + '\n')
                    self.log.see('end')
                    self.log.configure(state='disabled')
                elif kind == 'img':
                    from PIL import ImageTk
                    self.preview_img = ImageTk.PhotoImage(val)  # Tk objects only in the main thread
                    self.canvas.configure(image=self.preview_img, width=0, height=0)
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
                        self.info.configure(text=self.t('left') % (frac * 100, left // 60 + 1))
                    else:
                        self.info.configure(text='%d%%' % (frac * 100))
                elif kind == 'size':
                    self.size_txt = val
                    if not self.installing:
                        self.show_info()
                elif kind == 'done':
                    was_install, self.busy, self.installing = self.installing, False, False
                    self.set_busy(False)
                    self.show_info()
                    if was_install:
                        self.check_outdated()
                    if val:
                        messagebox.showinfo('Crisp UI', val)
        except queue.Empty:
            pass
        self.after(100, self.pump)

    def pick_game(self):
        d = filedialog.askdirectory(title=self.t('game_dialog'))
        if d:
            old = self.game.get()
            self.game.set(d)
            if self.apply_game():
                self.say(self.t('game') % d)
                self.auto_preview()
            else:
                self.game.set(old)

    def apply_game(self):
        g = self.game.get().strip()
        if not self.common.is_game(g):
            messagebox.showerror('Crisp UI', self.t('not_game') if g else self.t('game_missing'))
            return False
        os.environ['HOI4_GAME'] = g
        self.common.GAME = g
        self.common._INDEX = None
        return True

    def on_font(self):
        key = self.font_keys[self.font_box.current()]
        if key == 'file' and not self.pick_font():
            key = self.font.get() if self.font.get() != 'file' or self.fontfile.get() else 'crisp'
        self.font.set(key)
        self.font_label.set(self.t('f_' + key))
        self.update_font_rows()

    def pick_font(self):
        p = filedialog.askopenfilenames(title=self.t('font_dialog'), filetypes=[('Fonts', '*.ttf *.otf')])
        if p:
            self.fontfile.set(';'.join(p))
            self.font.set('file')
            self.update_font_rows()
        return bool(p)

    def update_font_rows(self):
        """The second row under the font list: the system font list or the chosen file."""
        self.sysbox.pack_forget()
        self.file_lbl.pack_forget()
        mode = self.font.get()
        if mode == 'system':
            self.sysbox.pack(fill='x', pady=(self.px(6), 0))
        elif mode == 'file':
            self.file_lbl.configure(text=', '.join(os.path.basename(p) for p in self.fontfile.get().split(';') if p))
            self.file_lbl.pack(fill='x', pady=(self.px(4), 0))
        else:  # an empty frame keeps its old height until something is packed and removed again
            self.font_holder.configure(height=1)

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
            txt += '\n' + self.t('ignored') % ', '.join(other)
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
        txt = '' if not r else self.t('out_game') % r[1:] if r[0] == 'game' else self.t('out_mods') % r[1]
        if txt and txt != self.notice_txt:
            self.say(txt)
        self.notice_txt = txt
        self.show_notice()

    def show_notice(self):
        """Above the button: the game or a mod was updated, the build has to be redone."""
        self.notice.configure(text=self.notice_txt)
        if self.notice_txt:
            self.notice.pack(anchor='w', pady=(0, self.px(8)), before=self.b_inst)
        else:
            self.notice.pack_forget()

    def update_size(self):
        mods = [d for n, d in self.playset] if self.use_playset.get() else []
        F = self.scale()
        if F is None:
            return

        def work():
            self.q.put(('size', self.t('needs_gb') % self.crisp.estimate_gb(F, mods)))
        threading.Thread(target=work, daemon=True).start()

    def scale(self):
        """Chosen factor: a tested preset or the custom size (both come from fixed lists)."""
        if self.mode.get() == 'custom':
            return float(self.custom.get())
        return dict(self.crisp.PRESETS)[self.preset.get()]

    def screen_label(self, w, h):
        """The entry of the screen list with this resolution, '' when it is not in the list."""
        return next((x[0] for x in self.crisp.SCREENS if '(%sx%s)' % (w, h) in x[0]), '')

    def pick_screen(self):
        """A screen from the list fills in its resolution (which then suggests the size)."""
        m = re.search(r'\((\d+)x(\d+)\)', self.screen.get())
        if m:
            self.scr_w.set(m.group(1))
            self.scr_h.set(m.group(2))

    def on_screen(self):
        """A typed screen height suggests the size; anything that is not a sensible height is ignored."""
        w, h = self.scr_w.get(), self.scr_h.get()
        label = self.screen_label(w, h)
        if self.screen.get() != label:
            self.screen.set(label)  # empty: a resolution of your own
        if h.isdigit() and 480 <= int(h) <= 20000:
            new = '%.2f' % self.crisp.recommended_scale(int(h))
            if self.custom.get() != new and getattr(self, '_last_h', None) != h:
                self.custom.set(new)
            self._last_h = h

    def update_mode_state(self):
        """Custom size on: its rows appear and the preset list is greyed out."""
        custom = self.mode.get() == 'custom'
        self.preset_box.configure(state='disabled' if custom else 'readonly')
        if custom:
            self.custom_box.pack(fill='x')
        else:
            self.custom_box.pack_forget()
            self.custom_holder.configure(height=1)

    def on_scale(self):
        self.update_mode_state()
        self.update_scale_note()
        self.auto_preview()
        self.update_size()
        self.check_outdated()

    def update_scale_note(self):
        custom = self.mode.get() == 'custom' and not self.crisp.is_preset(self.scale())
        self.scale_note.configure(text=self.t('custom_note') if custom else '')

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
        self.set_busy(True)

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

    def preview(self, quiet=True):
        if not self.common.is_game(self.game.get().strip()):
            return
        self.apply_game()
        try:
            mode, files = self.font_choice()
        except ValueError as ex:
            if not quiet:
                messagebox.showwarning('Crisp UI', str(ex))
            return
        F = self.scale()

        key = (F, mode, tuple(files or ()), self.lang, self.common.GAME)
        if key in self.pv_cache:  # already drawn in this session
            self.q.put(('img', self.pv_cache[key]))
            return

        def work():
            import fontgen, preview
            self.say(self.t('rendering'))
            fontgen.configure(mode, files)
            fontgen.FIT_CACHE_FILE = os.path.join(os.path.dirname(config_path()), 'fit_cache.json')
            tmp = tempfile.mkdtemp(prefix='crispui_')
            try:
                fontgen.run(F, tmp, only=preview.FONTS, log=lambda m: None)
                img = preview.make(self.common, tmp, F, width=int(664 * self.k))
            finally:
                import shutil
                shutil.rmtree(tmp, ignore_errors=True)
            self.pv_cache[key] = img
            self.q.put(('img', img))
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
        F = self.scale()
        mods = [d for n, d in self.playset] if self.use_playset.get() else []
        tag = self.playset_name if mods else ''  # each modded playset gets its own build
        out = os.path.join(self.common.mod_root(), self.crisp.mod_name(F, tag))
        fonts_only = self.crisp.same_build(out, F, mods)  # only the font changed -> 3 min instead of 10
        current = self.crisp.is_current(out, F, mods, mode, files)  # nothing changed -> just enable it

        if self.busy:
            return
        self.installing = True
        self.show_info()
        self.info.configure(text='0%')

        def work():
            start = time.time()
            self.crisp.build(F, out, mode, files, mods, None, True, log=self.say, fonts_only=fonts_only,
                             progress=lambda x: self.q.put(('prog', (x, start))),
                             playset_id=self.playset_id, tag=tag)
            return self.t('current' if current else 'done') % self.crisp.display_name(F, tag)
        self.run_bg(work)


def selftest(out_png):
    """Headless check of the frozen build: render fonts + preview without a window."""
    import crisp, common, fontgen, preview, i18n
    i18n.check()
    fontgen.configure('crisp')
    tmp = tempfile.mkdtemp(prefix='crispui_')
    fontgen.run(1.4, tmp, only=preview.FONTS, log=lambda m: None)
    img = preview.make(common, tmp, 1.4)
    # the window itself: every language, both size modes (a crash here must fail the self-test)
    saved = load_config()
    try:
        app = App()
        for lang, _, _ in LANGS:
            app.lang_var.set(lang)
            app.switch_lang()
            app.custom_on.set(True)
            for typed in ('', '7', '1440'):  # typing a resolution passes through nonsense
                app.scr_h.set(typed)
            assert app.scale() == crisp.recommended_scale(1440)
            app.scr_h.set('2160')
            assert app.scale() == crisp.recommended_scale(2160)
            for label, h in crisp.SCREENS:
                app.screen.set(label)
                app.pick_screen()
                assert app.scr_h.get() == str(h) and app.screen.get() == label, label
                assert app.scale() == crisp.recommended_scale(h), label
            app.scr_w.set('1234')
            assert app.screen.get() == ''
            app.custom_on.set(False)
            assert crisp.is_preset(app.scale())
            for i in (2, 0):
                app.font_box.current(i)
                app.on_font()
            app.toggle_log()
            app.update()
        preview.make(common, tmp, 1.4)  # with the labels of the last language
        app.destroy()
    finally:
        save_config(saved)  # don't change the user's language choice
    img.save(out_png)  # written only when everything above worked
    name, mods = crisp.active_playset()
    print('ok game=%s playset=%s mods=%d fonts=%d langs=%d' % (common.GAME, name, len(mods), len(scan_system_fonts()),
                                                              len(LANGS)))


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
