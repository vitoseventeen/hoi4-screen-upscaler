# Crisp UI for Hearts of Iron IV

Sharp UI for 1440p and 4K without the blurry stretch of the in-game "UI Scale".
Fonts are re-rendered from TrueType, layouts and textures are properly scaled — the game runs at UI scale 1.0.

Works with Ironman and achievements (only `gfx/` and `interface/` are touched).

## Installation

1. Download `CrispUI-<version>.zip` from [Releases](https://github.com/vitoseventeen/hoi4-screen-upscaler/releases) and extract the whole folder.
2. Close the launcher and the game.
3. Run `CrispUI.exe` from that folder (keep `_internal` next to it), pick your size, font, and playset, then press **Install**.
4. Launch the game. Crisp UI is enabled and UI scale is set to 1.0 automatically.

The app detects your screen and suggests the right size. You can also pick a custom scale (1.0 -- 2.5).
If the game or a mod updates, the app will tell you — just press Install again.

### "Windows protected your PC"

The exe is not code-signed yet, so Windows SmartScreen warns about it. Before extracting, right-click the zip →
**Properties** → tick **Unblock** → **OK**. If you already see the warning: **More info** → **Run anyway**.
Only do this for a zip from the Releases page; its SHA-256 is in the `.sha256` file next to it.
You can also [run it with Python](#running-with-python-without-the-exe) instead.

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

## Languages

The app window is available in 11 languages: English, Русский, Українська, Čeština, Polski, Deutsch,
Français, Español, Português (Brasil), Türkçe, 简体中文.

On Windows the app starts in your system language, or in English if it isn't on the list.
You can switch it any time with the language menu in the window.

## Running with Python (without the exe)

You need [Python 3](https://www.python.org/downloads/) (tested on 3.13).

```
git clone https://github.com/vitoseventeen/hoi4-screen-upscaler.git
cd hoi4-screen-upscaler
python -m pip install -r requirements.txt
python tools/crisp_ui_app.py
```

This opens the same window as `CrispUI.exe`. Instead of `git clone` you can also use **Code → Download ZIP** on GitHub.

Command line, without the window:

```
python tools/crisp.py build --scale 1.4 --playset
```

Options: `--scale 1.0..2.5`, `--font crisp|hoi4|custom --font-file a.ttf;b.ttf`,
`--fonts-only`, `--compress`, `--cjk`, `--out DIR`, `--no-install`.

If the game isn't found automatically, set `HOI4_GAME` to the game folder.

### Building the exe

```
pip install -r requirements.txt pyinstaller
python tools/build_exe.py 1.1
```

The result is `dist/CrispUI-1.1.zip`.

## Licence

Code: MIT (see `LICENSE`). Fonts in `tools/ttf/`: Ubuntu Font Licence / SIL OFL.
Hearts of Iron IV assets belong to Paradox Interactive.
