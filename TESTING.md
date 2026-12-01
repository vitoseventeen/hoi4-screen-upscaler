# Testing, known problems and how this project was made

## Tested setup
- Hearts of Iron IV 1.19.5 (Operation Postern), Windows 11, 2560x1440, Windows display scaling 125%
- Hearts of Iron IV 1.20.0: vanilla + FPS Map build rebuilt and audited
- In-game UI scale 1.0 with Crisp UI x1.2 and x1.4 (played, including ironman)
- Custom sizes (e.g. x1.3, x1.55) are built by the same code but were not checked in game
- Languages checked: Russian, English
- Packaged `CrispUI.exe`: headless self-test, real install into a launcher playset, single-instance check,
  English and Russian window

## Mods tested
| Mod | Result |
|---|---|
| FPS Map | built into the playset build; its icons scaled |
| Non Reflective Water | no interface files, ignored automatically |
| Equestria at War | played: main menu, politics, focus tree, decisions correct after the load-order fix |
| The Road to 56 | builds; 55k textures audited; found and fixed RXGB textures and a shared 18/19-frame strip |
| Millennium Dawn (+ FPS Map) | played: works; found and fixed a DX10 sRGB texture and fonts with a glyph id -1 |
| KaiserreduX (+ FPS Map) | builds and installs; 124k textures audited; clean |
| Ukraine Above All + Extended content (+ FPS Map, music mod) | builds and installs; 33k textures audited; clean |

"Audit clean" = every texture referenced by an interface sprite exists in the build at the scaled size
(`tools/audit.py`). "Played" = checked in game by the author; not every screen of every mod was opened.

## Problems found and solved
- **Blurry text at UI scale 1.4.** The engine draws bitmap fonts with real texture pixel coordinates (the
  `scaleW/scaleH` header is ignored), so a higher-resolution texture with old metrics is impossible.
  Solution: re-render every font from TrueType at the target size and scale the whole layout instead.
- **Half-transparent focus tree, artifacts behind the top bar.** Texture paths in `.gfx` files use `//`, `\\`
  or a `.tga` name for a `.dds` file; those sprites were not scaled while their borders were.
  Solution: normalise paths, try other extensions.
- **"Spy caught" / "operative killed" event window without background.** A 24-frame animation strip became
  17736 px wide at x1.4, above the GPU limit of 16384 px. The first fix dropped every second frame, but the game
  shows a frame by its number, so the window stayed empty. Now all frames are kept: the strip is shrunk until it
  fits and the elements that draw it get a matching `scale` (Millennium Dawn had a second such strip).
- **Continuous focus panel covered focuses.** Its position comes from `continuous_focus_position` in
  `common/national_focus` (pixels); the tree is scaled, that number is not, and `common/` can't be changed
  (achievement checksum). The panel content is now pushed down inside its own window by the missing distance,
  taken from the tallest focus tree, so it can't land on focuses; short trees get some empty space above it.
  Making the panel moveable was tried before and does not work (it jumps once, then sticks).
- **Operative event paper smaller than its text.** The shrunk strip is a window background, which has no `scale`.
  The sprite is now drawn again on top as an icon at the right size (not yet checked in game).
- **Font too bold.** Fitting a TTF against blurry low-resolution originals picks a heavier weight.
  Solution: one weight lighter by default; letter spacing from the TTF, never wider than the original layout.
- **Leader portraits too small.** Portraits are drawn at texture size times the element scale; `gfx/leaders`
  is scaled too.
- **Mods ship PNG files with a `.dds` extension** (Equestria at War). The loader checks the file content.
- **Different playsets need different builds.** Each playset with interface mods gets its own mod folder.
- **4K builds too big for GitHub Releases.** Large textures are DXT-compressed in builds of x1.8 and above.
- **Packaged exe used stale code.** PyInstaller caches modules; the exe is always built with `--clean`.
- **The Road to 56: a portrait in `RXGB` format** (DXT5 with red stored in alpha) could not be read. Added a decoder.
- **The Road to 56: one frame strip used by two sprites with 18 and 19 frames.** The scaled width was not divisible
  by 19, so frames drifted. The width is now chosen from the frame count that really divides the texture.
- **Millennium Dawn: a texture in DX10 `BC3_UNORM_SRGB` format** (DXGI 78) could not be read. sRGB variants of
  BC1/BC2/BC3/BC7 are now decoded like their plain twins (same bytes).
- **The audit reported false "wrong size" errors** for PNG files with a `.dds` name. The audit reads the real format now.
- **Mod menus stayed small (Equestria at War main menu, politics panel, header fonts).** The game does not load
  mods in playset order: `logs/system.log` showed Crisp UI loaded before Equestria at War, so the mod's own
  unscaled `.gui`/`.fnt` files won. The descriptor now lists the scaled mods as `dependencies`, which makes the
  game load Crisp UI after them.
- **Equestria at War build was 15 GB.** 8.6 GB of it were Chinese/Japanese/Korean fonts (incl. the map font,
  which should have been skipped). They are now only built when the game runs in one of these languages:
  the Equestria build went down to 6.4 GB.
- **Updated mods were not detected.** Only game updates were. The build now stores a fingerprint of each mod's
  interface and font files; the window says which mod was updated.
- **Millennium Dawn: two fonts failed** (a BMFont glyph with `id=-1`). Such glyphs are now skipped for TTF rendering.
- **Build without the GUI crashed** after progress reporting was added (missing check for "no progress callback").
  Found by the mod test builds before release.

## Known limitations
- Icons are upscaled, not redrawn: slightly soft.
- Some limits are hard-coded in the engine or in `common/` (which cannot be changed without breaking the ironman
  checksum), e.g. tooltip width. Long texts may wrap more or overflow at x1.4.
- Chinese, Japanese and Korean fonts are only upscaled.
- Scripted GUIs that set pixel positions from script files in `common/` are not scaled.
## How this was made
This project was developed with the help of an AI assistant (Claude by Anthropic, used through Claude Code):
the analysis of the game files, the tools and the documentation were written in conversation with it and
tested on a real installation. All code is open source under the MIT licence so anyone can read, check and
improve it. The tools only read the game files on your own computer and write a mod into your mod folder;
they do not download anything, collect data or change files that affect the ironman checksum.
