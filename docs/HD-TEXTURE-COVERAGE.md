# HD texture coverage audit

**Dr. Mario Miracle Cure 3DS HD PC-Port by edremix**

## Result

The existing Citra texture dump contains **403 PNG files**: **399 mip0 textures** and four lower-resolution mipmap images. Every mip0 filename has a corresponding PNG in the installed HD texture pack. The pack contains **428 PNGs**, including replacement aliases for matching source variants.

The four mipmap images do not need replacements: `pack.json` sets `skip_mipmap` to `true`, so Citra ignores mip levels after mip0 when loading custom textures. The dump-to-pack comparison therefore found **zero missing active texture replacements** among the captured files.

## Scope

This verifies the local texture dump that had already been collected for the project. It does not show that every level, language, animation or game mode has been played and dumped. A previously unseen game state could still expose a new texture. The 428 count also includes aliases, so it is not a count of unique illustrations.

No source dump, ROM, save or user data is included in this repository. To repeat the comparison, use the included audit script with the title-specific dump and pack folders:

```powershell
python tools/audit-texture-coverage.py `
  --dump "D:\Citra\user\dump\textures\000400000013BB00" `
  --pack "D:\Citra\user\load\textures\000400000013BB00"
```

The script reads `skip_mipmap` from `pack.json`, compares the active PNG filenames case-insensitively and lists any missing replacements. It does not copy, edit or publish textures.

## Visual limits

The texture pack can improve the game's surfaces and sprites. It cannot change the original 3D meshes, add polygons, widen the camera view or change gameplay. Higher internal resolution sharpens rasterized geometry, but does not remodel it.
