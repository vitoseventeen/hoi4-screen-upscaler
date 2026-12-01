# Crisp UI for Hearts of Iron IV

Sharp interface for 1440p and 4K. The in-game "UI Scale" stretches the small vanilla interface and blurs text.
Crisp UI builds the interface at the size you choose (fonts re-rendered from TrueType, layouts and icons scaled)
and the game runs at UI scale 1.0.

Ironman and achievements work: only `gfx/` and `interface/` files are changed.

## Quick start (Windows)
1. Download `CrispUI.exe` from Releases.
2. Close the Paradox launcher and the game.
3. Run `CrispUI.exe`, choose **UI size**, **Font** and **Playset**, press **Install** (5-15 min the first time).
   Interface size: the list holds the tested sizes for 1080p / 1440p / 4K and the one for your screen is
   already chosen. **Custom size**: choose your screen from the list or type its resolution, then pick any size from 1.0 to 2.5 in steps
   of 0.05 (not tested, small misalignments are possible).
   The window is available in English, Russian, Ukrainian, Czech, Polish, German, French, Spanish,
   Portuguese (Brazil), Turkish and Simplified Chinese (link at the bottom left; it starts in your system language).
4. Start the game from the launcher. Crisp UI is enabled in the chosen playset and the in-game UI scale is set to 1.0.

The window shows a preview at real size: left the game with its own UI scale (blurry), right Crisp UI,
below a 3x magnifier. It also shows progress with time left and the disk space the build needs.
When the game or a mod of the playset was updated, a note above the **Install** button says so: press it again.
Only one copy of the program can run at a time.

Pressing Install again is cheap: if nothing changed, the existing build is just enabled (seconds);
if only the font changed, only fonts are re-rendered (~3 min).

### Mods
Choose the launcher playset you play with. With **Scale these mods too** the interface of the mods in that
playset (e.g. Equestria at War, Kaiserreich, Millennium Dawn, The Road to 56, FPS Map) is scaled as well.
Each playset with mods gets its own build, e.g. `Crisp UI x1.4 (equestria)`.
Mods without interface files (music, sound, balance) are ignored.
After you add or remove an interface mod, press Install again. Without a rebuild nothing breaks,
but that mod's icons stay at normal size.
Crisp UI lists the scaled mods as dependencies in its descriptor, so the game loads it after them
(the game does not simply follow the playset order).
Total conversions usually disable ironman by themselves; Crisp UI never does.

### Fonts
- **Crisp** - default, sharp, slightly lighter than the original
- **Original HOI4 weight** - same thickness as the game
- **System font** / **Font file** - any `.ttf`/`.otf` with Latin and Cyrillic letters

Languages: every font is re-rendered with Latin and Cyrillic letters, so English, Russian, German, French,
Polish, Spanish etc. are sharp and you can switch the game language without rebuilding. Chinese, Japanese and Korean fonts are
scaled to the right size but not re-rendered (slightly soft). They take several GB, so they are only
included when the game language is Chinese, Japanese or Korean (or with `--cjk`). The prebuilt archives
do not include them. Switching the game to one of these languages needs a rebuild.

## Prebuilt archives (vanilla, no mods)
| Archive | Screen |
|---|---|
| `CrispUI_x1.25.zip` | 1440p, like UI scale 1.25 |
| `CrispUI_x1.4.zip` | 1440p, like UI scale 1.4 |
| `CrispUI_x1.9.zip` | 4K, same physical size as 1440p x1.25 |
| `CrispUI_x2.1.zip` | 4K, same physical size as 1440p x1.4 |

Other sizes and mod playsets: use `CrispUI.exe`.

Unzip into `Documents/Paradox Interactive/Hearts of Iron IV/mod/`, enable the mod in a launcher playset
(below other UI mods) and set **Settings -> Graphics -> UI Scale = 1.0**.

## Run from Python (Windows, macOS, Linux)
```
pip install -r requirements.txt
python tools/crisp_ui_app.py                         # the same window as the exe
python tools/crisp.py build --scale 1.4 --playset    # command line
python tools/crisp.py playset                        # show the active playset
```
Options: `--scale 1.0..2.5`, `--font crisp|hoi4|custom --font-file a.ttf;b.ttf`, `--fonts-only`, `--compress`,
`--cjk`, `--out DIR`, `--no-install`.
If the game is not found automatically, set `HOI4_GAME` to the game folder.

Build the exe: `pip install pyinstaller`, then from `tools/`:
```
python -m PyInstaller --clean --onefile --windowed --name CrispUI --icon icon.ico --add-data "ttf;ttf" --add-data "icon.png;." --hidden-import scipy.ndimage crisp_ui_app.py
```

## After a game or mod update
Crisp UI holds scaled copies of the game's and the mods' interface files. After an update these copies are
old: new buttons or windows may be missing or misplaced until you rebuild.
Open CrispUI: it says when the game or a mod in the playset was updated. Press Install to rebuild.

## Performance
Fonts and layouts cost nothing. Textures take more video memory than vanilla (a few hundred MB).
4K builds compress large textures. No noticeable FPS impact on a modern GPU.

## How it works / development
See `CLAUDE.md`. Publishing to the Workshop: `WORKSHOP.md`.

## Licence
Code: MIT (`LICENSE`). Fonts in `tools/ttf`: Ubuntu Font Licence / SIL OFL.
Hearts of Iron IV assets belong to Paradox Interactive.
