# Publishing to the Steam Workshop

1. The mod must be in `Documents\Paradox Interactive\Hearts of Iron IV\mod\crisp_ui_14` together with `crisp_ui_14.mod`
   (that's the state after building or unzipping a release).
2. Put a `thumbnail.png` (square, < 1 MB, e.g. a before/after screenshot) into the mod folder.
3. Paradox Launcher → **All installed mods** → **Upload mod** → choose **Crisp UI x1.4**, paste title/description below, upload.
4. After the upload the launcher writes `remote_file_id` into the descriptor — keep it, updates are uploaded through it.
5. Repeat for other sizes (x1.25, x2.1) as separate items; then create a Steam **collection**.

Before publishing:
- Build with free fonts (`set CRISP_FREE_FONTS=1`) so no Windows fonts are redistributed:
  `python tools/crisp.py build --scale 1.4 --no-install` (vanilla, no playset mods).
- The upload is ~3 GB uncompressed; `--compress` makes it smaller (slightly softer large backgrounds).
- A Workshop item is vanilla only. Players with UI mods should use `CrispUI.exe`, which builds against their playset.

---

## Title
Crisp UI x1.4 — Sharp Interface for 1440p (Ironman Compatible)

## Description (copy-paste)
```
Tired of blurry text when you use the in-game UI scale? This mod fixes it.

Instead of stretching the small vanilla UI, Crisp UI ships the whole interface pre-scaled:
- All fonts re-rendered from TrueType at the target size — sharp Latin and Cyrillic text
- Every window, button and panel scaled exactly x1.4 (same size as vanilla UI scale 1.4)
- All icons, backgrounds, event pictures and portraits upscaled with high-quality filtering

HOW TO USE
1. Enable the mod (place it BELOW other UI/icon mods such as FPS Map)
2. Settings -> Graphics -> UI Scale = 1.0  (the mod is already big — do NOT set 1.4)

Ironman & achievements compatible — only gfx/ and interface/ are changed, no checksum files.
Game version: 1.19.*

Playing with UI mods (Kaiserreich, Millennium Dawn, Equestria at War...) or another size?
Use the free CrispUI.exe from GitHub: it builds the mod for your own playset and screen.

Chinese / Japanese / Korean fonts are not included in this item.
Made with the help of an AI assistant (Claude); the code is open source (MIT).
```

## Tags
Graphics, Fixes, Utilities
