# Crisp UI for Hearts of Iron IV — context for Claude

## What this project is
A mod that makes the HOI4 UI sharp on 1440p/4K. Instead of the in-game "UI scale" (which stretches
the low-res UI and blurs text), the game runs at **UI scale 1.0** and the mod itself is drawn at
xF (presets 1.0 / 1.25 / 1.4 / 1.9 / 2.1, custom 1.0-2.5 in 0.05 steps):
- bitmap fonts are **re-rendered from TrueType** at the target size (sharp text);
- every geometry value in `interface/*.gui|*.gfx` is multiplied by F;
- every texture used by sprites is upscaled by F (Lanczos, premultiplied alpha, frame-aware).

Ironman-safe: the game checksum (`checksum_manifest.txt`) only covers `common/ events/ history/ map/`.
The mod only contains `gfx/` and `interface/`. **Never put anything into common/events/history/map.**

Game version at build time: 1.19.5 (Operation Postern). Language tested: Russian + English.

## Layout
- `tools/crisp.py` - core: `build()`, launcher integration (playsets in `launcher-v2.sqlite`, `dlc_load.json`,
  `settings.txt` gui_scale), CLI (`build`, `playset`), `PRESETS` / `SCREENS` / `SCALE_VALUES`.
  Writes `crisp_build.json` (scale, mods, game version, mod fingerprints, font, cjk) into the mod:
  `is_current()` -> nothing to do, `same_build()` -> fonts only, `outdated_info()` -> game/mod updated.
- `tools/crisp_ui_app.py` - Tk GUI (also the exe): dark two-column window, left size / font / playset and one
  Install button, right the preview. Per-monitor DPI aware, single instance (named mutex), language choice in
  `%APPDATA%/CrispUI/config.json`. Size: preset list, or "Custom size" = typed screen resolution (digits only,
  or a screen from the `SCREENS` list; the height suggests the size) + read-only spinbox. Tk objects (PhotoImage) are only created in `pump()` on the
  main thread - doing it in a worker gave "main thread is not in main loop".
  The preview caches font fits in `%APPDATA%/CrispUI/fit_cache.json` (`fontgen.cached_fit`, 11 s -> under 1 s).
  Hidden flags: `--selftest out.png` (opens the window in every language), `--install SCALE [--playset NAME]`.
- `tools/i18n.py` - window texts in 11 languages (`STR`, `LANGS`); `check()` compares keys and %-placeholders.
- `tools/common.py` - game/Steam/Documents auto-detection (Win/macOS/Linux), virtual filesystem (game + DLC + playset mods)
- `tools/scale_gui.py` - multiplies geometry keys (position, size, borderSize, maxWidth, margins, @vars)
- `tools/upscale_tex.py` - upscales sprite textures (+ `gfx/leaders`); `compress=True` -> DXT1/DXT5 for >=128x128 (4K builds)
- `tools/fontgen.py` - fits TTF to each original .fnt and re-renders it; `configure('crisp'|'hoi4'|'custom')`;
  free OFL substitutes when Windows/Office fonts are missing or `CRISP_FREE_FONTS=1` (used for public releases)
- `tools/fix_oversize.py` - frame strips wider than 16384 px (GPU limit): drop every 2nd frame, halve fps
- `tools/preview.py` - preview image: game button + text, vanilla stretched (left) vs Crisp (right), 3x magnifier
- `tools/make_release.py` - zip a build (optionally restoring vanilla icons over FPS Map ones)
- `tools/audit.py` - static check: every interface sprite exists in the build at the scaled size
- `BUILD.bat`, `CHANGE_FONT.bat` - thin wrappers around `crisp.py`
- gitignored: `release/` (zips -> GitHub Releases), `dist/` (exe), `build_out/` (scratch)

Mod naming: `crisp_ui_<scale>` for vanilla, `crisp_ui_<scale>_<playset>` when playset mods are included
(each modded playset needs its own build because the mods' interface files are baked in).

## Engine facts learned (important)
- Bitmap fonts: the engine uses REAL texture pixel coordinates; `scaleW/scaleH` in .fnt are ignored
  (proved by korean fonts: declared 256x256, texture 1024x1180). So a "hi-res texture with old metrics"
  trick is impossible -> fonts must be regenerated at the real target size.
- Texture paths in .gfx often contain `//` or `\\` and sometimes reference `.tga` while only `.dds` exists
  (engine falls back). Normalize paths and try alternative extensions, or sprites stay unscaled
  -> broken cornered-tile backgrounds (half-transparent focus tree, artifacts in topbar).
- Portraits (`gfx/leaders`) are drawn at texture size * iconType `scale` -> must be upscaled too.
- Flags use maskedShieldType masks -> upscaled masks are enough.
- `bordersize` of corneredTileSprite in .gfx is scaled together with the texture.
- `%` sizes (`100%%`) are left untouched. `scale`, frame counts, animation values are NOT scaled.
- `hoi_mapfont4` (world map labels) is skipped on purpose.
- Some cornered tiles have borders bigger than the texture in vanilla too — not a bug.
- Font fitting on blurry originals biases to heavier weights -> `CRISP_WEIGHT_SHIFT=-1` (one step lighter)
  and advances = min(TTF advance, original*F) so text never gets wider than the layout.

- GPU texture limit is 16384 px: `gfx/interface/events/event_operative_bg.dds` (24-frame strip, 12672 px) exceeded it
  at x1.4. Dropping frames does NOT work (the engine shows a frame by index -> empty window). `fix_oversize.py`
  keeps all frames, shrinks the strip to fit and multiplies/adds `scale` on the elements using the sprite.
  Parse .gfx with comments blanked: vanilla has commented-out duplicates of sprites.
- `continuous_focus_position` (common/national_focus, pixels) is not scaled and can't be (checksum), so the panel
  landed on focuses. Fix (`scale_gui.shift_continuous_focus`): the content of `continuous_focus_window` is moved
  down inside the window by (F-1) * the largest y of all loaded trees; the window gets taller by the same amount,
  its background and drag_scroll live in an inner `continuous_focus_bg` window. Checked in game at x1.4 (Sweden).
  Tried and rejected: `moveable = yes` inside the tree (jumps once, hit area no longer matches, sticks) and moving
  the panel into the root window as a moveable window (fixed on screen, always in the way).
- A shrunk oversize strip used as a window `background` (EventWindow_Operative) can't get a `scale`:
  `fix_oversize` keeps the background and adds an `iconType` `crisp_bg_<sprite>` with the scale on top of it.
  Compare vfs paths with normcase/normpath - a mismatch once overwrote a scaled .gui with the vanilla one.
- `supported_version` in the descriptor comes from the game version (`1.20.*`), not a constant.
- Bitmap fonts can't be switched at runtime; custom fonts are a build-time option (CHANGE_FONT.bat / GUI).
- Some mods (Equestria at War) ship PNG files with a .dds extension; `ddsio.read_dds` sniffs the content.
- Mods without interface/gfx UI dirs are filtered by `crisp.mod_has_ui()` and don't trigger rebuilds.
- `crisp_build.json` decides between nothing / fonts-only / full rebuild.
- CJK font subfolders are Lanczos-upscaled only (no TTF fit) and only built when the game language
  (`settings.txt` `language=`) is Chinese/Japanese/Korean - they add ~8 GB. `hoi_mapfont4*` is always skipped.
- **The game does not load mods in playset/dlc_load.json order** (`logs/system.log` "Active Mod" lines showed
  Crisp UI before Equestria at War, so EaW's unscaled .gui/.fnt won). `write_descriptor()` adds the scaled
  mods as `dependencies={...}` (their descriptor `name`), which forces Crisp UI to load after them.
- Mods may contain BMFont glyphs with `id=-1` (Millennium Dawn typewriter fonts): skipped for TTF rendering.
- PyInstaller caches compiled modules: always build the exe with `--clean` (`python -m PyInstaller`, the
  `pyinstaller` script is not on PATH here).

## Known limitations / ideas to improve
- Icons are upscaled, not redrawn (no HD source) -> slightly soft. Could try an AI upscaler (Real-ESRGAN) in `upscale_tex.py`.
- Engine-hardcoded sizes (tooltip width from defines in common/ — can't touch, checksum).
- Fonts without free TTF (Orator headers, AFL typewriter, small Arial/Garamond) are Lanczos-upscaled.
- Builds below x1.8 are uncompressed: vanilla x1.4 ~3.4 GB, big mods 6-9 GB. DXT compression would halve it.
- After a game/mod update the whole build is redone (no incremental rebuild).
- Top-right army/navy/air buttons sit ~4px above socket centre — same as vanilla, scaled.
- Long focus/event descriptions can overflow at x1.4 because engine-side tooltip/text limits are not scaled.
