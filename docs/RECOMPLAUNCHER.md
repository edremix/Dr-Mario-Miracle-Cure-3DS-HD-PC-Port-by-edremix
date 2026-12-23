# RecompLauncher support

This is the existing **Citra-based** HD edition, not a native recompilation. Integration does not change gameplay, HD artwork, the emulator core or save/config formats. The portable ZIP and conventional installer are version 1.1.3; only the portable ZIP is a RecompLauncher download.

## Play on Windows

Extract `DrMario-HD-PC-Port-1.1.3-Windows-x64.zip` to a **short, writable local folder**, then add that folder using RecompLauncher's Developer tools / Add a build. Catalog installation needs the portable ZIP attached to a release and the project listed on RecompLauncher. The Windows ZIP, Windows installer and Android APK share [release 1.1.3](https://github.com/edremix/Dr-Mario-Miracle-Cure-3DS-HD-PC-Port-by-edremix/releases/tag/v1.1.3); catalog listing approval is separate.

Easy Setup asks for your own Citra-readable `.3ds`, `.cci` or `.cxi` copy, title ID `000400000013BB00`. The ID identifies the game but does not certify decryption or an exact dump revision. CIA packages are not direct-play inputs to this starter. No ROM, decryption keys or firmware are downloaded or included.

Press Play to start the game directly. Resolution, screen layout, HD textures and window mode are available on the game's page. Windows starts in borderless fullscreen by default; choose **Windowed** in RecompLauncher or pass `--windowed` to use a normal resizable window. For a wide or ultrawide desktop, choose **Side by side**. **Stacked** keeps the original handheld order, while the upper-screen layouts give more room to gameplay when lower-screen touch input is not needed. No separate preparation step is needed: the emulator reads the selected ROM in place, so keep that file available.

Outside RecompLauncher, the portable `DrMario.exe` opens a ROM picker. `--settings` opens Citra's configuration window. The existing installer edition keeps its original no-argument behavior.

```powershell
.\DrMario.exe --game="D:\My dumps\DrMario.cxi"
```

Both `--game PATH` and `--game=PATH` are accepted. `--validate` checks the ROM header, runtime and settings initialization without opening Citra; failures return the profile's documented exit codes. `--fullscreen` and `--windowed` override the borderless fullscreen default.

## Data, updates and backups

Citra Qt 2104 uses `Emu/user` when that folder exists. Portable initialization creates it before starting Citra, turns off custom NAND/SDMC routing and clears external storage paths. All generated game data stays inside the installation:

| Data | Location relative to the installation |
| --- | --- |
| SD-card saves and NAND | `Emu/user/sdmc`, `Emu/user/nand` |
| Live settings | `Emu/user/config/qt-config.ini` |
| Logs | `Emu/user/log` |
| Shader/runtime caches | `Emu/user/shaders`, `Emu/user/cache` |
| Per-title Citra mods | `Emu/user/load/mods/000400000013BB00` |
| Shipped HD textures | `Emu/user/load/textures/000400000013BB00` |

The profile backs up SDMC, NAND and the small settings file in that order. Caches, textures and the player's ROM are not save entries. Settings use Citra's existing INI format, including its `\default` flags. Defaults are merged only where a key is absent; player changes and unrelated keys remain intact. RecompLauncher may edit its declared settings before starting the game.

The ZIP ships textures in the user folder but **never live settings, saves, logs or caches**. Those generated files survive in-place updates. The adapter does not move or copy old saves, install programs, ask for elevation, create directory links or use the registry. One session per installation prevents simultaneous settings initialization. Existing installer saves remain at their established location; the manifest lists only the portable paths.

**Remaining standard:** this historical Qt frontend has no whole-user-directory argument and does not honor `RECOMPLAUNCHER_DATA`. Its writes are within allowed `{install}` paths, but moving everything to the preferred `{data}` and its `cache` subfolder requires a Citra core/frontend change and rebuild. The profile therefore names the real portable paths, not hypothetical `{data}` paths. No `--data` option is advertised.

Use a short library path such as `C:\Games\DrMario`: the historical runtime can encounter long save filenames. Linux, Wine/Proton, Steam Deck and macOS have **not** been tested and no native build is shipped. Each declared path is under `{install}/Emu/user`, never `usr/`; a Proton build would still need testing of Windows path handling. No Linux compatibility is claimed.

There is no updater in the adapter or preparation step. Portable sessions force Citra's startup update check off. The ZIP excludes `maintenancetool.exe`; Citra's startup/manual check and maintenance actions depend on that executable (`UpdaterPrivate::HasUpdater` / `GetMaintenanceTool`). The adapter refuses to start if a maintenance tool has been added. RecompLauncher manages releases. No installer/uninstaller or registry integration is included in the ZIP.

## Build and package

Use Python 3, Visual Studio C++ x64 Build Tools and a Windows SDK. Supply the unchanged Citra Nightly 2104 runtime, the complete HD texture pack and its corresponding unified source from the project's source release. Build from this repository:

```powershell
python windows/build-portable.py --runtime "D:\BuildInputs\Emu" --textures "D:\BuildInputs\Emu\user\load\textures" --citra-source "D:\BuildInputs\citra-unified-source-20240303-0ff3440.tar.xz" --output "D:\Release"
```

The script compiles the same `DrMario.exe` players start, packages runtime files through an allowlist, checks for forbidden files, checks all 428 HD textures, includes the profile beside the executable and corresponding native source under `Sources`, verifies ZIP CRCs and writes SHA-256 checksums. Defaults are shipped separately as `Defaults/qt-config.ini`. Publish the resulting Windows ZIP as the PC build; keep source archives clearly named `source`/`Sources`. The updated 1.1.3 setup EXE is a conventional installer download on the shared release, not the RecompLauncher artifact; see [installer setup](WINDOWS-INSTALLER.md).

Optionally pass `--android-apk PATH` to copy the existing signed **ROM-free Android 1.1.3** APK to `DrMario-HD-1.1.3-Android-arm64.apk`. Both build version defaults are now 1.1.3. The APK is copied byte for byte to preserve its signature; passing another APK does not change its embedded version. Future Android code changes must increase `versionCode`, preserve the application ID and use the original release key. Never publish the bundled-ROM flavor.

Android 1.1.3 adds the official save door for its existing private game-save folder, launcher return behavior, controller-menu routing and an Android TV launcher entry/banner. The PC profile does not set `android_saves_shared`: Android and PC backups remain separate. See the [Android setup/update guide](ANDROID-RECOMPLAUNCHER.md). Real Android device, Binder authentication and cloud round-trip tests are still pending.

## Validate

Download the current [JSON schema](https://raw.githubusercontent.com/elripalda/RecompLauncher/main/docs/recomplauncher.schema.json), then validate with a JSON Schema Draft 7 implementation (for example Python's `jsonschema`). Run the adapter integration checks on Windows:

```powershell
python windows/test-portable.py --launcher "D:\Release\Extracted\DrMario.exe"
```

Also use RecompLauncher's Developer tab on the extracted folder: Check, pick your own copy, change each setting and press Play. Close normally to check backups. Re-test a new release over existing data. Automated header fixtures contain no game content and cannot replace real gameplay or a launcher end-to-end test.

Implementation follows [ADD-SUPPORT.md](https://github.com/elripalda/RecompLauncher/blob/main/docs/ADD-SUPPORT.md), the full [developer guide](https://github.com/elripalda/RecompLauncher/blob/main/docs/DEVELOPERS.md), its schema and [Android release guide](https://github.com/elripalda/RecompLauncher/blob/main/docs/ANDROID.md).
