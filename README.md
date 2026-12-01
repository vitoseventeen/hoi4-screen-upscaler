# Crisp UI for Hearts of Iron IV

Sharp UI for 1440p and 4K without the blurry stretch of the in-game "UI Scale".
Fonts are re-rendered from TrueType, layouts and textures are properly scaled — the game runs at UI scale 1.0.

Works with Ironman and achievements (only `gfx/` and `interface/` are touched).

## Installation

1. Download `CrispUI.exe` from [Releases](https://github.com/vitoseventeen/hoi4-screen-upscaler/releases).
2. Close the launcher and the game.
3. Run `CrispUI.exe`, pick your size, font, and playset, then press **Install**.
4. Launch the game. Crisp UI is enabled and UI scale is set to 1.0 automatically.

The app detects your screen and suggests the right size. You can also pick a custom scale (1.0 -- 2.5).
If the game or a mod updates, the app will tell you — just press Install again.

### Mods

Pick the launcher playset you play with. With **Scale these mods too** enabled, interface files from mods
like Kaiserreich, Equestria at War, Millennium Dawn, etc. are scaled as well.
Each modded playset gets its own build. Mods without UI files are ignored.

### Fonts

- **Crisp** — default, sharp, slightly lighter than vanilla
- **Original HOI4 weight** — same thickness as the game
- **System font** / **Font file** — any `.ttf`/`.otf` you like

Latin and Cyrillic are always sharp. CJK fonts are upscaled (not re-rendered) and only included
when the game language is Chinese, Japanese, or Korean.

## Prebuilt archives

| Archive | For |
|---|---|
| `CrispUI_x1.25.zip` | 1440p, like UI scale 1.25 |
| `CrispUI_x1.4.zip`  | 1440p, like UI scale 1.4 |
| `CrispUI_x1.9.zip`  | 4K, same physical size as 1440p x1.25 |
| `CrispUI_x2.1.zip`  | 4K, same physical size as 1440p x1.4 |

Unzip into `Documents/Paradox Interactive/Hearts of Iron IV/mod/`, enable the mod in a launcher playset,
and set **UI Scale = 1.0** in game settings. For other sizes or mod playsets, use `CrispUI.exe`.

## Running from source

```
pip install -r requirements.txt
python tools/crisp_ui_app.py                       # GUI (same as the exe)
python tools/crisp.py build --scale 1.4 --playset  # CLI
```

Options: `--scale 1.0..2.5`, `--font crisp|hoi4|custom --font-file a.ttf;b.ttf`,
`--fonts-only`, `--compress`, `--cjk`, `--out DIR`, `--no-install`.

If the game isn't found automatically, set `HOI4_GAME` to the game folder.

### Building the exe

```
pip install pyinstaller
cd tools
python -m PyInstaller --clean --onefile --windowed --name CrispUI --icon icon.ico \
  --add-data "ttf;ttf" --add-data "icon.png;." --hidden-import scipy.ndimage crisp_ui_app.py
```

## Licence

Code: MIT (see `LICENSE`). Fonts in `tools/ttf/`: Ubuntu Font Licence / SIL OFL.
Hearts of Iron IV assets belong to Paradox Interactive.

This project was developed with the help of an AI assistant.
