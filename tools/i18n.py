"""Window texts of the Crisp UI app. `STR[lang][key]`; a missing key falls back to English."""

LANGS = [  # code, name shown in the menu, Windows primary language ids
    ('en', 'English', (0x09,)),
    ('ru', 'Русский', (0x19, 0x23)),
    ('uk', 'Українська', (0x22,)),
    ('cs', 'Čeština', (0x05,)),
    ('pl', 'Polski', (0x15,)),
    ('de', 'Deutsch', (0x07,)),
    ('fr', 'Français', (0x0c,)),
    ('es', 'Español', (0x0a,)),
    ('pt', 'Português (Brasil)', (0x16,)),
    ('tr', 'Türkçe', (0x1f,)),
    ('zh', '简体中文', (0x04,)),
]

STR = {}

STR['en'] = {
    'own_res': 'or type your own',
    'size': 'Interface size', 'custom': 'Custom size', 'screen': 'Your screen', 'scale': 'Size',
    'custom_note': 'Not tested: small misalignments are possible',
    'font': 'Font', 'f_crisp': 'Crisp (default)', 'f_hoi4': 'Original HOI4 weight',
    'f_system': 'System font', 'f_file': 'Font file...', 'loading': '(loading...)', 'none_found': '(none found)',
    'playset': 'Playset', 'scale_mods': 'Also sharpen the mods',
    'mods_n': '%d mods', 'active': 'active', 'no_playsets': 'No playsets found',
    'no_ui_mods': 'No interface mods in this playset', 'ignored': 'no interface, skipped: %s',
    'install': 'Install', 'needs_gb': 'needs ~%s GB', 'time': '5-15 minutes', 'left': '%d%%  ~%d min left',
    'help': 'Help', 'language': 'Language', 'game_folder': 'Game folder', 'log': 'Log',
    'pv_title': 'How the game will look on your screen',
    'pv_vanilla': 'Now: game UI scale x%s (blurry)', 'pv_crisp': 'With Crisp UI (sharp)', 'pv_zoom': 'Magnifier x3:',
    'game': 'Game: %s', 'game_missing': 'Game not found. Click "Game folder".',
    'safe': 'Achievements and ironman work',
    'not_game': 'This is not a Hearts of Iron IV folder.', 'game_dialog': 'Hearts of Iron IV folder',
    'font_dialog': 'Font file(s) - regular and optionally bold',
    'choose_sys': 'Choose a system font.', 'choose_file': 'Choose a font file.',
    'no_fonts': 'Could not list system fonts: %s', 'no_db': 'Could not read launcher playsets: %s',
    'out_game': 'The game was updated (%s -> %s). Press Install to rebuild.',
    'out_mods': 'Mod updated: %s. Press Install to rebuild.',
    'rendering': 'Rendering preview...', 'prev_ready': 'Preview ready.',
    'close_launcher': 'Close the Paradox launcher and the game first.\n\nContinue anyway?',
    'done': 'Done. %s is enabled, in-game UI scale set to 1.0.\nStart the game from the launcher.',
    'current': '%s is already installed and up to date. It is enabled in the playset, in-game UI scale set to 1.0.',
    'error': 'Error: %s',
    'stages': ['scaling interface layout', 'upscaling interface textures', 'upscaling portraits',
               'rendering fonts', 'final fixes'],
    'help_text': """Crisp UI makes the Hearts of Iron IV interface sharp on 1440p and 4K screens.
The game's own UI scale stretches a small interface and blurs it. Crisp UI builds the interface
at the size you choose, and the game runs at UI scale 1.0.

How to use
1. Close the Paradox launcher and the game.
2. Interface size: the value for your screen is already chosen. "1440p - x1.4" looks as big as
   the in-game UI scale 1.4. Custom size: choose your screen from the list or type its resolution, then pick any size from 1.0 to 2.5.
3. Playset: choose the launcher playset you play with. "Also sharpen the mods" makes the interface
   of its mods sharp too.
4. Press Install. The first time takes 5-15 minutes. Then start the game from the launcher.

The picture on the right shows real game text on your screen: left - now, right - with Crisp UI.

Achievements and ironman work: only graphics and interface files are changed.
After a game or mod update, or after you change the mods in the playset, press Install again.
To remove: disable "Crisp UI" in the launcher playset.
Mod folder: Documents/Paradox Interactive/Hearts of Iron IV/mod/crisp_ui_<size>
""",
}

STR['ru'] = {
    'own_res': 'или впишите своё',
    'size': 'Размер интерфейса', 'custom': 'Свой размер', 'screen': 'Ваш экран', 'scale': 'Размер',
    'custom_note': 'Не проверено: возможны мелкие смещения',
    'font': 'Шрифт', 'f_crisp': 'Crisp (по умолчанию)', 'f_hoi4': 'Толщина как в HOI4',
    'f_system': 'Системный шрифт', 'f_file': 'Файл шрифта...', 'loading': '(загрузка...)', 'none_found': '(не найдено)',
    'playset': 'Плейсет', 'scale_mods': 'Сделать чёткими и моды',
    'mods_n': 'модов: %d', 'active': 'активный', 'no_playsets': 'Плейсеты не найдены',
    'no_ui_mods': 'В плейсете нет модов интерфейса', 'ignored': 'без интерфейса, пропущены: %s',
    'install': 'Установить', 'needs_gb': 'нужно ~%s ГБ', 'time': '5-15 минут', 'left': '%d%%  осталось ~%d мин',
    'help': 'Справка', 'language': 'Язык', 'game_folder': 'Папка игры', 'log': 'Журнал',
    'pv_title': 'Так будет выглядеть игра на вашем экране',
    'pv_vanilla': 'Сейчас: масштаб игры x%s (мыльно)', 'pv_crisp': 'С Crisp UI (чётко)', 'pv_zoom': 'Лупа x3:',
    'game': 'Игра: %s', 'game_missing': 'Игра не найдена. Нажмите «Папка игры».',
    'safe': 'Достижения и ironman работают',
    'not_game': 'Это не папка Hearts of Iron IV.', 'game_dialog': 'Папка Hearts of Iron IV',
    'font_dialog': 'Файл(ы) шрифта - обычный и, если есть, жирный',
    'choose_sys': 'Выберите системный шрифт.', 'choose_file': 'Выберите файл шрифта.',
    'no_fonts': 'Не удалось получить список шрифтов: %s', 'no_db': 'Не удалось прочитать плейсеты лаунчера: %s',
    'out_game': 'Игра обновилась (%s -> %s). Нажмите «Установить», чтобы пересобрать.',
    'out_mods': 'Обновился мод: %s. Нажмите «Установить», чтобы пересобрать.',
    'rendering': 'Рисую превью...', 'prev_ready': 'Превью готово.',
    'close_launcher': 'Сначала закройте лаунчер Paradox и игру.\n\nВсё равно продолжить?',
    'done': 'Готово. %s включён, масштаб интерфейса в игре выставлен на 1.0.\nЗапускайте игру из лаунчера.',
    'current': '%s уже установлен и актуален. Он включён в плейсете, масштаб интерфейса в игре - 1.0.',
    'error': 'Ошибка: %s',
    'stages': ['увеличиваю разметку интерфейса', 'увеличиваю текстуры интерфейса', 'увеличиваю портреты',
               'рисую шрифты', 'последние исправления'],
    'help_text': """Crisp UI делает интерфейс Hearts of Iron IV чётким на экранах 1440p и 4K.
Масштаб интерфейса в самой игре растягивает маленький интерфейс и размывает его. Crisp UI собирает
интерфейс сразу нужного размера, а игра работает с масштабом 1.0.

Как пользоваться
1. Закройте лаунчер Paradox и игру.
2. Размер интерфейса: значение для вашего экрана уже выбрано. «1440p - x1.4» выглядит как
   масштаб 1.4 в игре. Свой размер: выберите экран из списка или впишите его разрешение, потом выберите любой размер от 1.0 до 2.5.
3. Плейсет: выберите плейсет лаунчера, в который играете. «Сделать чёткими и моды» делает чётким
   и интерфейс его модов.
4. Нажмите «Установить». Первый раз это 5-15 минут. Потом запускайте игру из лаунчера.

Картинка справа - настоящий текст игры на вашем экране: слева - сейчас, справа - с Crisp UI.

Достижения и ironman работают: меняются только файлы графики и интерфейса.
После обновления игры или мода, или если поменяли моды в плейсете, нажмите «Установить» ещё раз.
Удалить: выключите «Crisp UI» в плейсете лаунчера.
Папка мода: Документы/Paradox Interactive/Hearts of Iron IV/mod/crisp_ui_<размер>
""",
}

STR['uk'] = {
    'own_res': 'або впишіть своє',
    'size': 'Розмір інтерфейсу', 'custom': 'Свій розмір', 'screen': 'Ваш екран', 'scale': 'Розмір',
    'custom_note': 'Не перевірено: можливі дрібні зміщення',
    'font': 'Шрифт', 'f_crisp': 'Crisp (типовий)', 'f_hoi4': 'Товщина як у HOI4',
    'f_system': 'Системний шрифт', 'f_file': 'Файл шрифту...', 'loading': '(завантаження...)', 'none_found': '(не знайдено)',
    'playset': 'Плейсет', 'scale_mods': 'Зробити чіткими й моди',
    'mods_n': 'модів: %d', 'active': 'активний', 'no_playsets': 'Плейсети не знайдено',
    'no_ui_mods': 'У плейсеті немає модів інтерфейсу', 'ignored': 'без інтерфейсу, пропущено: %s',
    'install': 'Встановити', 'needs_gb': 'потрібно ~%s ГБ', 'time': '5-15 хвилин', 'left': '%d%%  залишилось ~%d хв',
    'help': 'Довідка', 'language': 'Мова', 'game_folder': 'Тека гри', 'log': 'Журнал',
    'pv_title': 'Так виглядатиме гра на вашому екрані',
    'pv_vanilla': 'Зараз: масштаб гри x%s (розмито)', 'pv_crisp': 'З Crisp UI (чітко)', 'pv_zoom': 'Лупа x3:',
    'game': 'Гра: %s', 'game_missing': 'Гру не знайдено. Натисніть «Тека гри».',
    'safe': 'Досягнення та ironman працюють',
    'not_game': 'Це не тека Hearts of Iron IV.', 'game_dialog': 'Тека Hearts of Iron IV',
    'font_dialog': 'Файл(и) шрифту - звичайний і, якщо є, жирний',
    'choose_sys': 'Виберіть системний шрифт.', 'choose_file': 'Виберіть файл шрифту.',
    'no_fonts': 'Не вдалося отримати список шрифтів: %s', 'no_db': 'Не вдалося прочитати плейсети лаунчера: %s',
    'out_game': 'Гра оновилася (%s -> %s). Натисніть «Встановити», щоб перезібрати.',
    'out_mods': 'Оновився мод: %s. Натисніть «Встановити», щоб перезібрати.',
    'rendering': 'Малюю попередній перегляд...', 'prev_ready': 'Попередній перегляд готовий.',
    'close_launcher': 'Спочатку закрийте лаунчер Paradox і гру.\n\nУсе одно продовжити?',
    'done': 'Готово. %s увімкнено, масштаб інтерфейсу в грі встановлено на 1.0.\nЗапускайте гру з лаунчера.',
    'current': '%s уже встановлено, він актуальний. Його увімкнено в плейсеті, масштаб інтерфейсу в грі - 1.0.',
    'error': 'Помилка: %s',
    'stages': ['збільшую розмітку інтерфейсу', 'збільшую текстури інтерфейсу', 'збільшую портрети',
               'малюю шрифти', 'останні виправлення'],
    'help_text': """Crisp UI робить інтерфейс Hearts of Iron IV чітким на екранах 1440p і 4K.
Масштаб інтерфейсу в самій грі розтягує маленький інтерфейс і розмиває його. Crisp UI збирає
інтерфейс одразу потрібного розміру, а гра працює з масштабом 1.0.

Як користуватися
1. Закрийте лаунчер Paradox і гру.
2. Розмір інтерфейсу: значення для вашого екрана вже вибрано. «1440p - x1.4» виглядає як
   масштаб 1.4 у грі. Свій розмір: виберіть екран зі списку або впишіть його роздільність, потім виберіть будь-який розмір від 1.0 до 2.5.
3. Плейсет: виберіть плейсет лаунчера, у який граєте. «Зробити чіткими й моди» робить чітким
   і інтерфейс його модів.
4. Натисніть «Встановити». Першого разу це 5-15 хвилин. Потім запускайте гру з лаунчера.

Картинка праворуч - справжній текст гри на вашому екрані: ліворуч - зараз, праворуч - з Crisp UI.

Досягнення та ironman працюють: змінюються лише файли графіки та інтерфейсу.
Після оновлення гри чи мода, або якщо змінили моди в плейсеті, натисніть «Встановити» ще раз.
Видалити: вимкніть «Crisp UI» у плейсеті лаунчера.
Тека мода: Документи/Paradox Interactive/Hearts of Iron IV/mod/crisp_ui_<розмір>
""",
}

STR['cs'] = {
    'own_res': 'nebo zadejte vlastní',
    'size': 'Velikost rozhraní', 'custom': 'Vlastní velikost', 'screen': 'Vaše obrazovka', 'scale': 'Velikost',
    'custom_note': 'Netestováno: možné drobné posuny',
    'font': 'Písmo', 'f_crisp': 'Crisp (výchozí)', 'f_hoi4': 'Tloušťka jako v HOI4',
    'f_system': 'Systémové písmo', 'f_file': 'Soubor písma...', 'loading': '(načítání...)', 'none_found': '(nenalezeno)',
    'playset': 'Playset', 'scale_mods': 'Zaostřit i módy',
    'mods_n': 'módů: %d', 'active': 'aktivní', 'no_playsets': 'Žádné playsety nenalezeny',
    'no_ui_mods': 'V playsetu nejsou módy rozhraní', 'ignored': 'bez rozhraní, přeskočeno: %s',
    'install': 'Nainstalovat', 'needs_gb': 'potřeba ~%s GB', 'time': '5-15 minut', 'left': '%d%%  zbývá ~%d min',
    'help': 'Nápověda', 'language': 'Jazyk', 'game_folder': 'Složka hry', 'log': 'Záznam',
    'pv_title': 'Takto bude hra vypadat na vaší obrazovce',
    'pv_vanilla': 'Nyní: měřítko hry x%s (rozmazané)', 'pv_crisp': 'S Crisp UI (ostré)', 'pv_zoom': 'Lupa x3:',
    'game': 'Hra: %s', 'game_missing': 'Hra nenalezena. Klikněte na „Složka hry“.',
    'safe': 'Achievementy a ironman fungují',
    'not_game': 'Toto není složka Hearts of Iron IV.', 'game_dialog': 'Složka Hearts of Iron IV',
    'font_dialog': 'Soubor(y) písma - běžné a případně tučné',
    'choose_sys': 'Vyberte systémové písmo.', 'choose_file': 'Vyberte soubor písma.',
    'no_fonts': 'Nepodařilo se načíst systémová písma: %s', 'no_db': 'Nepodařilo se načíst playsety launcheru: %s',
    'out_game': 'Hra byla aktualizována (%s -> %s). Klikněte na „Nainstalovat“ pro nové sestavení.',
    'out_mods': 'Mód byl aktualizován: %s. Klikněte na „Nainstalovat“ pro nové sestavení.',
    'rendering': 'Vykresluji náhled...', 'prev_ready': 'Náhled je připraven.',
    'close_launcher': 'Nejprve zavřete Paradox launcher a hru.\n\nPřesto pokračovat?',
    'done': 'Hotovo. %s je zapnutý, měřítko rozhraní ve hře je nastaveno na 1.0.\nSpusťte hru z launcheru.',
    'current': '%s je již nainstalován a aktuální. Je zapnutý v playsetu, měřítko rozhraní ve hře je 1.0.',
    'error': 'Chyba: %s',
    'stages': ['zvětšuji rozložení rozhraní', 'zvětšuji textury rozhraní', 'zvětšuji portréty',
               'vykresluji písma', 'závěrečné opravy'],
    'help_text': """Crisp UI zaostří rozhraní Hearts of Iron IV na obrazovkách 1440p a 4K.
Měřítko rozhraní ve hře roztahuje malé rozhraní a rozmazává ho. Crisp UI sestaví rozhraní
rovnou ve zvolené velikosti a hra běží s měřítkem 1.0.

Jak na to
1. Zavřete Paradox launcher a hru.
2. Velikost rozhraní: hodnota pro vaši obrazovku je už vybraná. „1440p - x1.4“ vypadá stejně velké
   jako měřítko 1.4 ve hře. Vlastní velikost: vyberte obrazovku ze seznamu nebo zadejte její rozlišení a zvolte velikost od 1.0 do 2.5.
3. Playset: vyberte playset launcheru, se kterým hrajete. „Zaostřit i módy“ zaostří také
   rozhraní jeho módů.
4. Klikněte na „Nainstalovat“. Poprvé to trvá 5-15 minut. Potom spusťte hru z launcheru.

Obrázek vpravo ukazuje skutečný text hry na vaší obrazovce: vlevo - nyní, vpravo - s Crisp UI.

Achievementy a ironman fungují: mění se jen soubory grafiky a rozhraní.
Po aktualizaci hry nebo módu, nebo když změníte módy v playsetu, klikněte znovu na „Nainstalovat“.
Odebrání: vypněte „Crisp UI“ v playsetu launcheru.
Složka módu: Dokumenty/Paradox Interactive/Hearts of Iron IV/mod/crisp_ui_<velikost>
""",
}

STR['pl'] = {
    'own_res': 'lub wpisz własną',
    'size': 'Rozmiar interfejsu', 'custom': 'Własny rozmiar', 'screen': 'Twój ekran', 'scale': 'Rozmiar',
    'custom_note': 'Nietestowane: możliwe drobne przesunięcia',
    'font': 'Czcionka', 'f_crisp': 'Crisp (domyślna)', 'f_hoi4': 'Grubość jak w HOI4',
    'f_system': 'Czcionka systemowa', 'f_file': 'Plik czcionki...', 'loading': '(wczytywanie...)', 'none_found': '(nie znaleziono)',
    'playset': 'Playset', 'scale_mods': 'Wyostrz także mody',
    'mods_n': 'modów: %d', 'active': 'aktywny', 'no_playsets': 'Nie znaleziono playsetów',
    'no_ui_mods': 'W playsecie nie ma modów interfejsu', 'ignored': 'bez interfejsu, pominięto: %s',
    'install': 'Zainstaluj', 'needs_gb': 'potrzeba ~%s GB', 'time': '5-15 minut', 'left': '%d%%  zostało ~%d min',
    'help': 'Pomoc', 'language': 'Język', 'game_folder': 'Folder gry', 'log': 'Dziennik',
    'pv_title': 'Tak gra będzie wyglądać na twoim ekranie',
    'pv_vanilla': 'Teraz: skala gry x%s (rozmyte)', 'pv_crisp': 'Z Crisp UI (ostre)', 'pv_zoom': 'Lupa x3:',
    'game': 'Gra: %s', 'game_missing': 'Nie znaleziono gry. Kliknij „Folder gry”.',
    'safe': 'Osiągnięcia i ironman działają',
    'not_game': 'To nie jest folder Hearts of Iron IV.', 'game_dialog': 'Folder Hearts of Iron IV',
    'font_dialog': 'Plik(i) czcionki - zwykła i opcjonalnie pogrubiona',
    'choose_sys': 'Wybierz czcionkę systemową.', 'choose_file': 'Wybierz plik czcionki.',
    'no_fonts': 'Nie udało się wczytać czcionek systemowych: %s', 'no_db': 'Nie udało się odczytać playsetów launchera: %s',
    'out_game': 'Gra została zaktualizowana (%s -> %s). Kliknij „Zainstaluj”, aby zbudować ponownie.',
    'out_mods': 'Mod został zaktualizowany: %s. Kliknij „Zainstaluj”, aby zbudować ponownie.',
    'rendering': 'Rysuję podgląd...', 'prev_ready': 'Podgląd gotowy.',
    'close_launcher': 'Najpierw zamknij launcher Paradox i grę.\n\nKontynuować mimo to?',
    'done': 'Gotowe. %s jest włączony, skala interfejsu w grze ustawiona na 1.0.\nUruchom grę z launchera.',
    'current': '%s jest już zainstalowany i aktualny. Jest włączony w playsecie, skala interfejsu w grze to 1.0.',
    'error': 'Błąd: %s',
    'stages': ['powiększam układ interfejsu', 'powiększam tekstury interfejsu', 'powiększam portrety',
               'rysuję czcionki', 'ostatnie poprawki'],
    'help_text': """Crisp UI wyostrza interfejs Hearts of Iron IV na ekranach 1440p i 4K.
Skala interfejsu w grze rozciąga mały interfejs i go rozmywa. Crisp UI buduje interfejs
od razu w wybranym rozmiarze, a gra działa ze skalą 1.0.

Jak używać
1. Zamknij launcher Paradox i grę.
2. Rozmiar interfejsu: wartość dla twojego ekranu jest już wybrana. „1440p - x1.4” wygląda tak jak
   skala 1.4 w grze. Własny rozmiar: wybierz ekran z listy lub wpisz jego rozdzielczość i wybierz rozmiar od 1.0 do 2.5.
3. Playset: wybierz playset launchera, z którym grasz. „Wyostrz także mody” wyostrza również
   interfejs jego modów.
4. Kliknij „Zainstaluj”. Za pierwszym razem trwa to 5-15 minut. Potem uruchom grę z launchera.

Obraz po prawej pokazuje prawdziwy tekst gry na twoim ekranie: po lewej - teraz, po prawej - z Crisp UI.

Osiągnięcia i ironman działają: zmieniane są tylko pliki grafiki i interfejsu.
Po aktualizacji gry lub moda albo po zmianie modów w playsecie kliknij „Zainstaluj” ponownie.
Usuwanie: wyłącz „Crisp UI” w playsecie launchera.
Folder moda: Dokumenty/Paradox Interactive/Hearts of Iron IV/mod/crisp_ui_<rozmiar>
""",
}

STR['de'] = {
    'own_res': 'oder selbst eintippen',
    'size': 'Größe der Oberfläche', 'custom': 'Eigene Größe', 'screen': 'Dein Bildschirm', 'scale': 'Größe',
    'custom_note': 'Nicht getestet: kleine Verschiebungen möglich',
    'font': 'Schrift', 'f_crisp': 'Crisp (Standard)', 'f_hoi4': 'Originale HOI4-Stärke',
    'f_system': 'Systemschrift', 'f_file': 'Schriftdatei...', 'loading': '(lädt...)', 'none_found': '(nichts gefunden)',
    'playset': 'Playset', 'scale_mods': 'Auch die Mods schärfen',
    'mods_n': '%d Mods', 'active': 'aktiv', 'no_playsets': 'Keine Playsets gefunden',
    'no_ui_mods': 'Keine Interface-Mods in diesem Playset', 'ignored': 'ohne Interface, übersprungen: %s',
    'install': 'Installieren', 'needs_gb': 'braucht ~%s GB', 'time': '5-15 Minuten', 'left': '%d%%  noch ~%d Min',
    'help': 'Hilfe', 'language': 'Sprache', 'game_folder': 'Spielordner', 'log': 'Protokoll',
    'pv_title': 'So sieht das Spiel auf deinem Bildschirm aus',
    'pv_vanilla': 'Jetzt: UI-Skalierung x%s (unscharf)', 'pv_crisp': 'Mit Crisp UI (scharf)', 'pv_zoom': 'Lupe x3:',
    'game': 'Spiel: %s', 'game_missing': 'Spiel nicht gefunden. Klicke auf „Spielordner“.',
    'safe': 'Errungenschaften und Ironman funktionieren',
    'not_game': 'Das ist kein Hearts of Iron IV-Ordner.', 'game_dialog': 'Hearts of Iron IV-Ordner',
    'font_dialog': 'Schriftdatei(en) - normal und optional fett',
    'choose_sys': 'Wähle eine Systemschrift.', 'choose_file': 'Wähle eine Schriftdatei.',
    'no_fonts': 'Systemschriften konnten nicht gelesen werden: %s', 'no_db': 'Launcher-Playsets konnten nicht gelesen werden: %s',
    'out_game': 'Das Spiel wurde aktualisiert (%s -> %s). Klicke auf „Installieren“, um neu zu bauen.',
    'out_mods': 'Mod aktualisiert: %s. Klicke auf „Installieren“, um neu zu bauen.',
    'rendering': 'Vorschau wird erstellt...', 'prev_ready': 'Vorschau fertig.',
    'close_launcher': 'Schließe zuerst den Paradox-Launcher und das Spiel.\n\nTrotzdem fortfahren?',
    'done': 'Fertig. %s ist aktiviert, die UI-Skalierung im Spiel steht auf 1.0.\nStarte das Spiel über den Launcher.',
    'current': '%s ist bereits installiert und aktuell. Es ist im Playset aktiviert, die UI-Skalierung im Spiel steht auf 1.0.',
    'error': 'Fehler: %s',
    'stages': ['Layout wird skaliert', 'Texturen werden vergrößert', 'Porträts werden vergrößert',
               'Schriften werden gerendert', 'letzte Korrekturen'],
    'help_text': """Crisp UI macht die Oberfläche von Hearts of Iron IV auf 1440p- und 4K-Bildschirmen scharf.
Die UI-Skalierung des Spiels streckt eine kleine Oberfläche und macht sie unscharf. Crisp UI baut
die Oberfläche direkt in der gewählten Größe, und das Spiel läuft mit UI-Skalierung 1.0.

So geht's
1. Schließe den Paradox-Launcher und das Spiel.
2. Größe der Oberfläche: Der Wert für deinen Bildschirm ist schon gewählt. „1440p - x1.4“ wirkt so groß
   wie UI-Skalierung 1.4 im Spiel. Eigene Größe: Bildschirm aus der Liste wählen oder Auflösung eintippen und eine Größe von 1.0 bis 2.5 wählen.
3. Playset: Wähle das Launcher-Playset, mit dem du spielst. „Auch die Mods schärfen“ macht auch
   die Oberfläche seiner Mods scharf.
4. Klicke auf „Installieren“. Beim ersten Mal dauert es 5-15 Minuten. Starte dann das Spiel über den Launcher.

Das Bild rechts zeigt echten Spieltext auf deinem Bildschirm: links - jetzt, rechts - mit Crisp UI.

Errungenschaften und Ironman funktionieren: Es werden nur Grafik- und Interface-Dateien geändert.
Nach einem Spiel- oder Mod-Update oder wenn du die Mods im Playset änderst: erneut „Installieren“ klicken.
Entfernen: „Crisp UI“ im Launcher-Playset deaktivieren.
Mod-Ordner: Dokumente/Paradox Interactive/Hearts of Iron IV/mod/crisp_ui_<Größe>
""",
}

STR['fr'] = {
    'own_res': 'ou saisissez la vôtre',
    'size': "Taille de l'interface", 'custom': 'Taille personnalisée', 'screen': 'Votre écran', 'scale': 'Taille',
    'custom_note': 'Non testé : de légers décalages sont possibles',
    'font': 'Police', 'f_crisp': 'Crisp (par défaut)', 'f_hoi4': "Graisse d'origine de HOI4",
    'f_system': 'Police système', 'f_file': 'Fichier de police...', 'loading': '(chargement...)', 'none_found': '(aucune trouvée)',
    'playset': 'Playset', 'scale_mods': 'Rendre aussi les mods nets',
    'mods_n': '%d mods', 'active': 'actif', 'no_playsets': 'Aucun playset trouvé',
    'no_ui_mods': "Aucun mod d'interface dans ce playset", 'ignored': 'sans interface, ignorés : %s',
    'install': 'Installer', 'needs_gb': 'nécessite ~%s Go', 'time': '5-15 minutes', 'left': '%d%%  ~%d min restantes',
    'help': 'Aide', 'language': 'Langue', 'game_folder': 'Dossier du jeu', 'log': 'Journal',
    'pv_title': 'Voici le rendu du jeu sur votre écran',
    'pv_vanilla': 'Actuel : échelle du jeu x%s (flou)', 'pv_crisp': 'Avec Crisp UI (net)', 'pv_zoom': 'Loupe x3 :',
    'game': 'Jeu : %s', 'game_missing': 'Jeu introuvable. Cliquez sur « Dossier du jeu ».',
    'safe': 'Les succès et le mode Ironman fonctionnent',
    'not_game': "Ce n'est pas un dossier Hearts of Iron IV.", 'game_dialog': 'Dossier Hearts of Iron IV',
    'font_dialog': 'Fichier(s) de police - normal et éventuellement gras',
    'choose_sys': 'Choisissez une police système.', 'choose_file': 'Choisissez un fichier de police.',
    'no_fonts': 'Impossible de lister les polices système : %s', 'no_db': 'Impossible de lire les playsets du launcher : %s',
    'out_game': 'Le jeu a été mis à jour (%s -> %s). Cliquez sur « Installer » pour reconstruire.',
    'out_mods': 'Mod mis à jour : %s. Cliquez sur « Installer » pour reconstruire.',
    'rendering': "Rendu de l'aperçu...", 'prev_ready': 'Aperçu prêt.',
    'close_launcher': "Fermez d'abord le launcher Paradox et le jeu.\n\nContinuer quand même ?",
    'done': "Terminé. %s est activé, l'échelle de l'interface en jeu est réglée sur 1.0.\nLancez le jeu depuis le launcher.",
    'current': "%s est déjà installé et à jour. Il est activé dans le playset, l'échelle de l'interface en jeu est 1.0.",
    'error': 'Erreur : %s',
    'stages': ["mise à l'échelle de l'interface", 'agrandissement des textures', 'agrandissement des portraits',
               'rendu des polices', 'corrections finales'],
    'help_text': """Crisp UI rend l'interface de Hearts of Iron IV nette sur les écrans 1440p et 4K.
L'échelle d'interface du jeu étire une petite interface et la rend floue. Crisp UI construit l'interface
directement à la taille choisie, et le jeu tourne avec une échelle de 1.0.

Mode d'emploi
1. Fermez le launcher Paradox et le jeu.
2. Taille de l'interface : la valeur adaptée à votre écran est déjà choisie. « 1440p - x1.4 » paraît aussi
   grand que l'échelle 1.4 du jeu. Taille personnalisée : choisissez votre écran dans la liste ou saisissez sa résolution et
   choisissez une taille de 1.0 à 2.5.
3. Playset : choisissez le playset du launcher avec lequel vous jouez. « Rendre aussi les mods nets »
   rend nette l'interface de ses mods.
4. Cliquez sur « Installer ». La première fois prend 5 à 15 minutes. Lancez ensuite le jeu depuis le launcher.

L'image à droite montre du vrai texte du jeu sur votre écran : à gauche - actuel, à droite - avec Crisp UI.

Les succès et le mode Ironman fonctionnent : seuls les fichiers graphiques et d'interface sont modifiés.
Après une mise à jour du jeu ou d'un mod, ou si vous changez les mods du playset, cliquez à nouveau sur « Installer ».
Pour supprimer : désactivez « Crisp UI » dans le playset du launcher.
Dossier du mod : Documents/Paradox Interactive/Hearts of Iron IV/mod/crisp_ui_<taille>
""",
}

STR['es'] = {
    'own_res': 'o escribe la tuya',
    'size': 'Tamaño de la interfaz', 'custom': 'Tamaño personalizado', 'screen': 'Tu pantalla', 'scale': 'Tamaño',
    'custom_note': 'No probado: puede haber pequeños desajustes',
    'font': 'Fuente', 'f_crisp': 'Crisp (predeterminada)', 'f_hoi4': 'Grosor original de HOI4',
    'f_system': 'Fuente del sistema', 'f_file': 'Archivo de fuente...', 'loading': '(cargando...)', 'none_found': '(no se encontró ninguna)',
    'playset': 'Playset', 'scale_mods': 'Hacer nítidos también los mods',
    'mods_n': '%d mods', 'active': 'activo', 'no_playsets': 'No se encontraron playsets',
    'no_ui_mods': 'No hay mods de interfaz en este playset', 'ignored': 'sin interfaz, omitidos: %s',
    'install': 'Instalar', 'needs_gb': 'necesita ~%s GB', 'time': '5-15 minutos', 'left': '%d%%  quedan ~%d min',
    'help': 'Ayuda', 'language': 'Idioma', 'game_folder': 'Carpeta del juego', 'log': 'Registro',
    'pv_title': 'Así se verá el juego en tu pantalla',
    'pv_vanilla': 'Ahora: escala del juego x%s (borroso)', 'pv_crisp': 'Con Crisp UI (nítido)', 'pv_zoom': 'Lupa x3:',
    'game': 'Juego: %s', 'game_missing': 'No se encontró el juego. Haz clic en «Carpeta del juego».',
    'safe': 'Los logros y el modo Ironman funcionan',
    'not_game': 'Esta no es una carpeta de Hearts of Iron IV.', 'game_dialog': 'Carpeta de Hearts of Iron IV',
    'font_dialog': 'Archivo(s) de fuente - normal y, opcionalmente, negrita',
    'choose_sys': 'Elige una fuente del sistema.', 'choose_file': 'Elige un archivo de fuente.',
    'no_fonts': 'No se pudieron listar las fuentes del sistema: %s', 'no_db': 'No se pudieron leer los playsets del launcher: %s',
    'out_game': 'El juego se actualizó (%s -> %s). Pulsa «Instalar» para reconstruir.',
    'out_mods': 'Mod actualizado: %s. Pulsa «Instalar» para reconstruir.',
    'rendering': 'Generando vista previa...', 'prev_ready': 'Vista previa lista.',
    'close_launcher': 'Cierra primero el launcher de Paradox y el juego.\n\n¿Continuar de todos modos?',
    'done': 'Listo. %s está activado y la escala de la interfaz del juego está en 1.0.\nInicia el juego desde el launcher.',
    'current': '%s ya está instalado y actualizado. Está activado en el playset y la escala de la interfaz del juego es 1.0.',
    'error': 'Error: %s',
    'stages': ['escalando la interfaz', 'ampliando texturas de la interfaz', 'ampliando retratos',
               'generando fuentes', 'ajustes finales'],
    'help_text': """Crisp UI hace nítida la interfaz de Hearts of Iron IV en pantallas 1440p y 4K.
La escala de interfaz del juego estira una interfaz pequeña y la vuelve borrosa. Crisp UI construye
la interfaz directamente al tamaño que elijas, y el juego funciona con escala 1.0.

Cómo usarlo
1. Cierra el launcher de Paradox y el juego.
2. Tamaño de la interfaz: el valor para tu pantalla ya está elegido. «1440p - x1.4» se ve tan grande como
   la escala 1.4 del juego. Tamaño personalizado: elige tu pantalla en la lista o escribe su resolución y elige un tamaño de 1.0 a 2.5.
3. Playset: elige el playset del launcher con el que juegas. «Hacer nítidos también los mods» mejora
   también la interfaz de sus mods.
4. Pulsa «Instalar». La primera vez tarda 5-15 minutos. Después inicia el juego desde el launcher.

La imagen de la derecha muestra texto real del juego en tu pantalla: izquierda - ahora, derecha - con Crisp UI.

Los logros y el modo Ironman funcionan: solo se cambian archivos de gráficos e interfaz.
Tras una actualización del juego o de un mod, o si cambias los mods del playset, pulsa «Instalar» otra vez.
Para quitarlo: desactiva «Crisp UI» en el playset del launcher.
Carpeta del mod: Documentos/Paradox Interactive/Hearts of Iron IV/mod/crisp_ui_<tamaño>
""",
}

STR['pt'] = {
    'own_res': 'ou digite a sua',
    'size': 'Tamanho da interface', 'custom': 'Tamanho personalizado', 'screen': 'Sua tela', 'scale': 'Tamanho',
    'custom_note': 'Não testado: pequenos desalinhamentos são possíveis',
    'font': 'Fonte', 'f_crisp': 'Crisp (padrão)', 'f_hoi4': 'Espessura original do HOI4',
    'f_system': 'Fonte do sistema', 'f_file': 'Arquivo de fonte...', 'loading': '(carregando...)', 'none_found': '(nenhuma encontrada)',
    'playset': 'Playset', 'scale_mods': 'Deixar os mods nítidos também',
    'mods_n': '%d mods', 'active': 'ativo', 'no_playsets': 'Nenhum playset encontrado',
    'no_ui_mods': 'Não há mods de interface neste playset', 'ignored': 'sem interface, ignorados: %s',
    'install': 'Instalar', 'needs_gb': 'precisa de ~%s GB', 'time': '5-15 minutos', 'left': '%d%%  faltam ~%d min',
    'help': 'Ajuda', 'language': 'Idioma', 'game_folder': 'Pasta do jogo', 'log': 'Registro',
    'pv_title': 'É assim que o jogo vai ficar na sua tela',
    'pv_vanilla': 'Agora: escala do jogo x%s (borrado)', 'pv_crisp': 'Com Crisp UI (nítido)', 'pv_zoom': 'Lupa x3:',
    'game': 'Jogo: %s', 'game_missing': 'Jogo não encontrado. Clique em "Pasta do jogo".',
    'safe': 'Conquistas e modo Ironman funcionam',
    'not_game': 'Esta não é uma pasta do Hearts of Iron IV.', 'game_dialog': 'Pasta do Hearts of Iron IV',
    'font_dialog': 'Arquivo(s) de fonte - normal e, opcionalmente, negrito',
    'choose_sys': 'Escolha uma fonte do sistema.', 'choose_file': 'Escolha um arquivo de fonte.',
    'no_fonts': 'Não foi possível listar as fontes do sistema: %s', 'no_db': 'Não foi possível ler os playsets do launcher: %s',
    'out_game': 'O jogo foi atualizado (%s -> %s). Clique em "Instalar" para reconstruir.',
    'out_mods': 'Mod atualizado: %s. Clique em "Instalar" para reconstruir.',
    'rendering': 'Gerando prévia...', 'prev_ready': 'Prévia pronta.',
    'close_launcher': 'Feche primeiro o launcher da Paradox e o jogo.\n\nContinuar mesmo assim?',
    'done': 'Pronto. %s está ativado e a escala da interface no jogo foi definida como 1.0.\nInicie o jogo pelo launcher.',
    'current': '%s já está instalado e atualizado. Está ativado no playset e a escala da interface no jogo é 1.0.',
    'error': 'Erro: %s',
    'stages': ['escalando o layout da interface', 'ampliando texturas da interface', 'ampliando retratos',
               'gerando fontes', 'ajustes finais'],
    'help_text': """O Crisp UI deixa a interface do Hearts of Iron IV nítida em telas 1440p e 4K.
A escala de interface do jogo estica uma interface pequena e a deixa borrada. O Crisp UI constrói
a interface já no tamanho escolhido, e o jogo roda com escala 1.0.

Como usar
1. Feche o launcher da Paradox e o jogo.
2. Tamanho da interface: o valor para a sua tela já está escolhido. "1440p - x1.4" fica tão grande quanto
   a escala 1.4 do jogo. Tamanho personalizado: escolha sua tela na lista ou digite a resolução dela e escolha um tamanho de 1.0 a 2.5.
3. Playset: escolha o playset do launcher com que você joga. "Deixar os mods nítidos também" melhora
   também a interface dos mods dele.
4. Clique em "Instalar". A primeira vez leva 5-15 minutos. Depois inicie o jogo pelo launcher.

A imagem à direita mostra texto real do jogo na sua tela: esquerda - agora, direita - com Crisp UI.

Conquistas e modo Ironman funcionam: apenas arquivos gráficos e de interface são alterados.
Depois de uma atualização do jogo ou de um mod, ou se você mudar os mods do playset, clique em "Instalar" de novo.
Para remover: desative "Crisp UI" no playset do launcher.
Pasta do mod: Documentos/Paradox Interactive/Hearts of Iron IV/mod/crisp_ui_<tamanho>
""",
}

STR['tr'] = {
    'own_res': 'veya kendiniz yazın',
    'size': 'Arayüz boyutu', 'custom': 'Özel boyut', 'screen': 'Ekranınız', 'scale': 'Boyut',
    'custom_note': 'Test edilmedi: küçük kaymalar olabilir',
    'font': 'Yazı tipi', 'f_crisp': 'Crisp (varsayılan)', 'f_hoi4': 'Özgün HOI4 kalınlığı',
    'f_system': 'Sistem yazı tipi', 'f_file': 'Yazı tipi dosyası...', 'loading': '(yükleniyor...)', 'none_found': '(bulunamadı)',
    'playset': 'Playset', 'scale_mods': 'Modları da netleştir',
    'mods_n': '%d mod', 'active': 'etkin', 'no_playsets': 'Playset bulunamadı',
    'no_ui_mods': 'Bu playsette arayüz modu yok', 'ignored': 'arayüzsüz, atlandı: %s',
    'install': 'Kur', 'needs_gb': '~%s GB gerekir', 'time': '5-15 dakika', 'left': '%d%%  ~%d dk kaldı',
    'help': 'Yardım', 'language': 'Dil', 'game_folder': 'Oyun klasörü', 'log': 'Günlük',
    'pv_title': 'Oyun ekranınızda böyle görünecek',
    'pv_vanilla': 'Şimdi: oyun ölçeği x%s (bulanık)', 'pv_crisp': 'Crisp UI ile (net)', 'pv_zoom': 'Büyüteç x3:',
    'game': 'Oyun: %s', 'game_missing': 'Oyun bulunamadı. "Oyun klasörü"ne tıklayın.',
    'safe': 'Başarımlar ve ironman çalışır',
    'not_game': 'Bu bir Hearts of Iron IV klasörü değil.', 'game_dialog': 'Hearts of Iron IV klasörü',
    'font_dialog': 'Yazı tipi dosyaları - normal ve isteğe bağlı kalın',
    'choose_sys': 'Bir sistem yazı tipi seçin.', 'choose_file': 'Bir yazı tipi dosyası seçin.',
    'no_fonts': 'Sistem yazı tipleri listelenemedi: %s', 'no_db': 'Launcher playsetleri okunamadı: %s',
    'out_game': 'Oyun güncellendi (%s -> %s). Yeniden oluşturmak için "Kur"a basın.',
    'out_mods': 'Mod güncellendi: %s. Yeniden oluşturmak için "Kur"a basın.',
    'rendering': 'Önizleme hazırlanıyor...', 'prev_ready': 'Önizleme hazır.',
    'close_launcher': 'Önce Paradox launcher\'ı ve oyunu kapatın.\n\nYine de devam edilsin mi?',
    'done': 'Tamam. %s etkinleştirildi, oyun içi arayüz ölçeği 1.0 yapıldı.\nOyunu launcher\'dan başlatın.',
    'current': '%s zaten kurulu ve güncel. Playsette etkin, oyun içi arayüz ölçeği 1.0.',
    'error': 'Hata: %s',
    'stages': ['arayüz düzeni ölçekleniyor', 'arayüz dokuları büyütülüyor', 'portreler büyütülüyor',
               'yazı tipleri oluşturuluyor', 'son düzeltmeler'],
    'help_text': """Crisp UI, Hearts of Iron IV arayüzünü 1440p ve 4K ekranlarda netleştirir.
Oyunun kendi arayüz ölçeği küçük bir arayüzü gerer ve bulanıklaştırır. Crisp UI arayüzü doğrudan
seçtiğiniz boyutta oluşturur ve oyun 1.0 arayüz ölçeğiyle çalışır.

Nasıl kullanılır
1. Paradox launcher'ı ve oyunu kapatın.
2. Arayüz boyutu: ekranınıza uygun değer zaten seçili. "1440p - x1.4", oyundaki 1.4 ölçeği kadar büyük
   görünür. Özel boyut: ekranınızı listeden seçin veya çözünürlüğünü yazın ve 1.0 ile 2.5 arasında bir boyut seçin.
3. Playset: oynadığınız launcher playsetini seçin. "Modları da netleştir" o playsetteki modların
   arayüzünü de netleştirir.
4. "Kur"a basın. İlk seferde 5-15 dakika sürer. Sonra oyunu launcher'dan başlatın.

Sağdaki resim ekranınızdaki gerçek oyun metnini gösterir: solda - şimdi, sağda - Crisp UI ile.

Başarımlar ve ironman çalışır: yalnızca grafik ve arayüz dosyaları değiştirilir.
Oyun veya mod güncellemesinden sonra ya da playsetteki modları değiştirirseniz yeniden "Kur"a basın.
Kaldırmak için: launcher playsetinde "Crisp UI"yi devre dışı bırakın.
Mod klasörü: Belgeler/Paradox Interactive/Hearts of Iron IV/mod/crisp_ui_<boyut>
""",
}

STR['zh'] = {
    'own_res': '或自行输入',
    'size': '界面大小', 'custom': '自定义大小', 'screen': '你的屏幕', 'scale': '大小',
    'custom_note': '未经测试：可能有轻微错位',
    'font': '字体', 'f_crisp': 'Crisp（默认）', 'f_hoi4': 'HOI4 原版粗细',
    'f_system': '系统字体', 'f_file': '字体文件...', 'loading': '（加载中...）', 'none_found': '（未找到）',
    'playset': '播放集', 'scale_mods': '同时让模组变清晰',
    'mods_n': '%d 个模组', 'active': '当前', 'no_playsets': '未找到播放集',
    'no_ui_mods': '此播放集中没有界面模组', 'ignored': '无界面，已跳过：%s',
    'install': '安装', 'needs_gb': '需要约 %s GB', 'time': '5-15 分钟', 'left': '%d%%  剩余约 %d 分钟',
    'help': '帮助', 'language': '语言', 'game_folder': '游戏文件夹', 'log': '日志',
    'pv_title': '游戏在你的屏幕上的效果',
    'pv_vanilla': '现在：游戏界面缩放 x%s（模糊）', 'pv_crisp': '使用 Crisp UI（清晰）', 'pv_zoom': '放大 3 倍：',
    'game': '游戏：%s', 'game_missing': '未找到游戏。请点击“游戏文件夹”。',
    'safe': '成就和铁人模式可用',
    'not_game': '这不是 Hearts of Iron IV 的文件夹。', 'game_dialog': 'Hearts of Iron IV 文件夹',
    'font_dialog': '字体文件 - 常规体，可选粗体',
    'choose_sys': '请选择一个系统字体。', 'choose_file': '请选择一个字体文件。',
    'no_fonts': '无法列出系统字体：%s', 'no_db': '无法读取启动器播放集：%s',
    'out_game': '游戏已更新（%s -> %s）。请点击“安装”重新生成。',
    'out_mods': '模组已更新：%s。请点击“安装”重新生成。',
    'rendering': '正在生成预览...', 'prev_ready': '预览已就绪。',
    'close_launcher': '请先关闭 Paradox 启动器和游戏。\n\n仍要继续吗？',
    'done': '完成。%s 已启用，游戏内界面缩放已设为 1.0。\n请从启动器启动游戏。',
    'current': '%s 已安装且为最新。它已在播放集中启用，游戏内界面缩放为 1.0。',
    'error': '错误：%s',
    'stages': ['缩放界面布局', '放大界面贴图', '放大头像', '渲染字体', '最后修正'],
    'help_text': """Crisp UI 让 Hearts of Iron IV 的界面在 1440p 和 4K 屏幕上变得清晰。
游戏自带的界面缩放会把小界面拉伸，导致模糊。Crisp UI 直接按你选择的大小生成界面，
游戏则以 1.0 的界面缩放运行。

使用方法
1. 关闭 Paradox 启动器和游戏。
2. 界面大小：已为你的屏幕选好数值。“1440p - x1.4”看起来与游戏内 1.4 缩放一样大。
   自定义大小：从列表中选择你的屏幕或输入其分辨率，并选择 1.0 到 2.5 之间的任意大小。
3. 播放集：选择你游玩时使用的启动器播放集。“同时让模组变清晰”会让其中模组的界面也变清晰。
4. 点击“安装”。第一次需要 5-15 分钟。之后从启动器启动游戏。

右侧图片显示的是你屏幕上的真实游戏文字：左边是现在，右边是使用 Crisp UI 之后。

成就和铁人模式可用：只修改图形和界面文件。
游戏或模组更新后，或者更改了播放集中的模组后，请再次点击“安装”。
卸载：在启动器播放集中禁用“Crisp UI”。
模组文件夹：文档/Paradox Interactive/Hearts of Iron IV/mod/crisp_ui_<大小>
""",
}


def check():
    """Every language has every key with the same %-placeholders as English (run by the self-test)."""
    import re
    ph = lambda s: re.findall(r'%[sd%]', s)
    for code, _, _ in LANGS:
        for k, v in STR['en'].items():
            t = STR[code].get(k)
            assert t is not None, (code, k)
            if isinstance(v, list):
                assert len(t) == len(v), (code, k)
            else:
                assert ph(t) == ph(v), (code, k)
    return True
