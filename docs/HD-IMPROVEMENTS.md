# What changed in the HD edition

**Dr. Mario Miracle Cure 3DS HD PC-Port by edremix**

The HD edition combines replacement artwork, original-faithful texture upscaling and higher-resolution rendering with standalone Citra-based Windows and Android packages. The original game rules and 3D models are retained.

## Texture coverage and approach

- **428 of 428 currently captured texture files have replacements.** This count includes hash variants of the same artwork; it is not a count of 428 independently redrawn images. A direct audit of the available Citra dump found all 399 mip0 PNGs covered; four mip1/mip2 files are intentionally skipped by the pack's `skip_mipmap` option. See [texture coverage audit](HD-TEXTURE-COVERAGE.md).
- Selected sprites, symbols, labels, backgrounds and interface pieces were redrawn at higher resolution. The original layout and state colours were retained.
- Remaining artwork was upscaled without redesigning it. The completion pass covered 132 remaining source groups / 175 hash variants, including portraits, logos, font atlases and model/material textures.
- Small transparent sprites and suitable font atlases use xBRZ-based scaling. Continuous UV/material textures use Lanczos scaling to preserve their arrangement.
- Original texture identifiers, UV positions, proportions and animation states were preserved so replacement images stay aligned with the game.

## Capsules, viruses and special pieces

- Higher-resolution red, yellow and blue virus artwork, including multiple animation poses.
- Cleaner capsule halves, highlights and colour transitions, with matching horizontal and vertical orientations.
- Correctly rounded outer capsule ends and single detached pieces. Internal join edges remain straight where two halves meet; genuinely square block pieces retain their original role.
- Additional moving, falling and state-dependent variants were covered so the game does not switch as often between improved and low-resolution artwork during animation.
- Improved C coins, coloured/glowing rings, V/L/R special pieces, bombs, hands, arrows and direction symbols, including inactive and darker states.

## Menus, HUD and typography

- Reworked menu buttons, selection frames, clipboard/bottle frames, laboratory panels and related interface surfaces.
- Cleaner difficulty, speed, mode, training and results labels, including variants such as EASY, MED, SLOW, TRAINING, BASIC and ADVANCED.
- Improved white, yellow and dark numeric sets, countdown graphics and punctuation.
- Updated score/status labels such as TIME, HIGH SCORE, SCORE, ELIMINATED and MAX ELIM.
- Cleaner controller prompts and action symbols, including A/B/L/R/Y, swap/rotation indicators, warnings and award icons.
- The final surface pass replaced 16 previously upscaled menu surfaces with cleaner HD templates. Corresponding left/right end pieces were derived from the same template to keep their joins consistent.

## Effects, transparency and clipping fixes

- Higher-resolution stars, sparkles, particles, smoke, light rings, coloured glow points and purple flash phases.
- The appropriate source channel format was preserved: brightness masks remain brightness masks, while transparent effects keep their alpha behaviour.
- Repeated border pixels were separated from the useful artwork area. New content was fitted into the original sampled region instead of extending into neighbouring or repeated texels.
- The clipped HUD capsule and affected yellow digits were corrected. Additional digits, L/R prompts, small buttons and labels received the same boundary treatment.
- Alpha bounds and texture previews were checked. Where required, artwork was kept inside the original sampling area with a half-source-pixel safety margin.
- Edge clamping and channel handling in the upscaling pipeline address transparent-corner artefacts without rearranging the texture atlas.

## Characters, environments and rendering

- Mario/Luigi portraits, logos, font atlases and remaining character/model/material textures were upscaled faithfully where a redraw was not used.
- Laboratory-room surfaces, playfield borders and selected character textures were improved.
- **The 3D meshes were not replaced.** Higher-resolution textures and rendering do not add polygons or change character geometry.
- The established Windows HD configuration uses up to 10x internal resolution; resolution remains configurable. This improves rasterization detail but is separate from texture replacement.
- Android includes the same 428 replacement filenames with textures limited to a maximum 2048-pixel edge. Its initial rendering profile uses Vulkan and 3x internal resolution.
- Asynchronous custom-texture loading is enabled. Full texture preloading is disabled in the supplied fresh-install profiles following the earlier startup/stability work.

## Windows release 1.1 packaging

- English launcher messages, installer, About information and edition-specific PDF/HTML installation guides.
- Release title: **Dr. Mario Miracle Cure 3DS HD PC-Port by edremix**.
- Standalone Citra runtime and HD textures; no separate Citra installation is required.
- The public installer asks for a compatible ROM, checks its title ID and copies it into the installation. No ROM is distributed on GitHub.
- The established shorter external save-data location is retained to avoid failures caused by deeply nested Windows save paths.
- In-place installation preserves configuration. Uninstallation keeps external saves and generated user data.

## Android release 1.0.1 packaging and controls

- ARM64 Citra-based APK with first-use ROM import and automatic HD-texture setup in app-owned storage.
- Added standard Android gamepad mappings as fallback while retaining explicit input mappings in the app.
- Corrected interaction between directional key events and joystick/hat-axis events: a neutral axis no longer clears a direction still held as a key.
- Added mapping and controller-test access from the starter, invalid-axis protection and safe handling of a missing input device.
- The input correction passed 44 automated mapping/direction-state checks and was confirmed working by the user with a GameSir G8 Plus.

## Ultrawide screenshots and limits

The screenshot gallery shows actual Citra output. Ultrawide and super-ultrawide examples demonstrate arranging the two original 3DS screens inside a wider desktop viewport. Their original aspect ratios are preserved; black margins may remain. The Windows launcher defaults to borderless fullscreen; RecompLauncher exposes windowed mode and the existing stacked, upper-screen and side-by-side Citra layouts.

This is a display-layout demonstration, not a claim that the game has a new camera, extended 3D field of view or a native ultrawide game patch. Screenshot dimensions and layout notes are listed in the [gallery](SCREENSHOTS.md).

## What is still outside the verified scope?

- Coverage is complete for the texture dumps collected so far. A previously unseen mode, language or animation can still expose an additional original texture.
- The HD work does not alter game rules, redesign all 3D models or unlock the frame rate.
- Performance depends on resolution, GPU/driver and device. A high internal resolution is not a performance guarantee.
- The historical Android Citra core uses 4 KB ELF alignment; a 16 KB Android system can require compatibility mode.
- The public repository and release assets contain no game ROM or private release signing key.
