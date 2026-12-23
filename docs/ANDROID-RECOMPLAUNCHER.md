# Android 1.1.3 — installation, controllers and RecompLauncher

**Dr. Mario Miracle Cure 3DS HD PC-Port by edremix**

This ROM-free Android update carries forward RecompLauncher game-save integration, return-to-library behavior and controller menu navigation. The Citra Nightly 2104 core, the seven ARM64 libraries and all 428 HD textures are unchanged. Windows and Android are published together as version 1.1.3.

## Install or update

1. Download `DrMario-HD-1.1.3-Android-arm64.apk` from the [shared Windows and Android release](https://github.com/edremix/Dr-Mario-Miracle-Cure-3DS-HD-PC-Port-by-edremix/releases/tag/v1.1.3).
2. Install it **over the existing ROM-free Android 1.0.1 app**. Do not uninstall first: the application ID and release signing certificate are unchanged, so the existing ROM import, local saves, graphics settings and controller mappings remain in the same private app storage.
3. If this is a new installation, select your own compatible Dr. Mario: Miracle Cure `.3ds`, `.cci` or `.cxi` dump (title ID `000400000013BB00`). No ROM, decryption keys or firmware are included or fetched.
4. Pair your controller before opening the app. Existing custom mappings in this Dr. Mario app take precedence over the existing gamepad defaults.

Requires ARM64 and Android 9 or newer. The existing native Citra libraries still use 4 KB alignment; this update does not remove their historical 16 KB Android compatibility limitation. This is the same `.importer` package as the old ROM-free APK, not the separate `.complete` package. The APK has versionName `1.1.3` and versionCode `413` (previously `1.1.2` / `412`).

## RecompLauncher and cloud saves

Open the game from the **official signed RecompLauncher Android app**. Its usual account/backup/cloud settings control synchronization. Dr. Mario does not create its own cloud account or upload service. Listing availability and approval are still managed by RecompLauncher; adding support does not itself approve the project for its catalog.

The app implements the official RecompLauncher **save door**. The launcher can discover it automatically and back up/restore the game's existing private save directory while the game is closed. No files are moved and no broad Android storage permission is added. Only RecompLauncher's expected package name **and** release signing certificate are accepted by the provider.

Only this game's normal SDMC save directory and its format metadata are exposed:

```text
files/citra-user/sdmc/Nintendo 3DS/
  00000000000000000000000000000000/
  00000000000000000000000000000000/
  title/00040000/0013bb00/data/
```

That directory contains the normal game save (`00000001/savedata.dat`) and its sibling format metadata. The path follows Citra's `ArchiveSource_SDSaveData` implementation and its fixed system/SD-card IDs. The imported ROM, installed game content, textures, emulator configuration, caches and keys are outside the exposed root. Emulator save states are not part of this cloud-save integration.

**Android and Windows cloud-save sets remain separate.** `android_saves_shared` is deliberately not enabled: the existing PC profile backs up multiple places, including a Qt config file, whereas Android exposes only the game's data folder. Automatic phone-to-PC synchronization is not claimed or enabled.

When started with RecompLauncher's `RECOMPLAUNCHER="1"` intent extra, the starter returns to the launcher after the game is closed and `NativeLibrary.isRunning()` becomes false. A short wait avoids immediately returning while Citra is still shutting down. If shutdown has not completed after ten seconds, the starter stays visible instead of claiming the game is finished. When opened normally, it returns to its own starter as before.

## Controller and TV use

- **Starter:** use the D-pad or left stick to move focus, **A** to select and **B/Back** to exit. There is also an Exit / Return to library button. The scrollable layout supports portrait and landscape.
- **In game:** Back, Menu, or an **unmapped** Mode button opens/closes Citra's menu. A Mode button with an explicit user mapping keeps its game mapping. Android may reserve some controllers' system/Home buttons; Back or the touch menu remains available.
- **Citra menu:** D-pad/stick focus navigation, A selection and B dismissal are routed to the menu instead of being injected into the game. Opening the menu releases held emulated buttons/sticks, and closing it restores game focus. Select Exit and confirm to close the game normally.
- **Mapping:** use Map gamepad / Gamepad-Belegung; Test gamepad / Gamepad testen retains the existing diagnostics. The 1.0.1 fallback mappings, including the GameSir G8 Plus fixes, are unchanged.
- **Android TV:** the APK has a `LEANBACK_LAUNCHER` entry and a wide banner using the existing icon. A touchscreen is optional. The Android/system document picker still determines how ROM selection behaves with a particular remote or controller.

Starter labels have English defaults and German translations. No promise of completely controller-only operation across every Android/system dialog is made until a device test is completed.

## Build and verification

Use the repository's `android/build-rom-free.py` with the published ROM-free 1.0.1 APK as the verified native/texture input. Its SHA-256 is pinned. Set `DRMARIO_KEYSTORE` and `DRMARIO_KEYPASS` locally, then supply Java 17, SDK 34 and a Gradle cache:

```powershell
python android/build-rom-free.py --base-apk "D:\Inputs\DrMario-HD-1.0.1-Android-arm64.apk" --jdk "D:\Tools\jdk17" --sdk "D:\Tools\android-sdk" --gradle-cache "D:\Tools\gradle-cache" --output "D:\Release"
python android/tests/run-checks.py --jdk "D:\Tools\jdk17"
```

Use `--offline` when the required Gradle dependencies are cached. The script builds only the ROM-free `importRom` flavor, refuses stale game/private files in its source sets, verifies the same release certificate, checks package/version/ARM64/TV metadata, confirms all native and texture bytes match the old release, and audits the APK and nested texture archive for game/key files. Private signing material is never included in the repository or source archive.

Validation for this update:

- Signed release APK built successfully; same application ID and certificate as 1.0.1.
- Seven native libraries and all 428 HD textures verified unchanged; ROM-free APK/archive audit passed.
- 37 save-door authorization, path confinement, temporary write, list/read/move/delete and restore logic checks passed using **test-only Android API doubles**.
- 21 menu-input direction/deadzone/repeat checks and the existing 44 gamepad mapping/held-direction checks passed.
- Compiled manifest checked for the exact save-only root, `.recompsaves` authority, launcher package visibility and TV category. The official provider source is byte-for-byte unchanged (upstream Git blob `c71fbfd56d7266f860ca4e1fd6105179a85aa194`).
- The historical resource set still produces 18 existing `ExtraTranslation` lint errors in Finnish/Korean/Norwegian resources; none are in the new launcher strings. The project's existing non-blocking lint setting is unchanged.

**Not tested:** installation/update on a real phone or TV, Android Binder certificate authorization, the actual GameSir menu experience, launcher discovery, real cloud upload/restore, or an end-to-end launcher shutdown/backup round trip. JVM API doubles test logic, not the Android OS. A successful build is not a device/cloud verification.

Recommended device check: update the old ROM-free app in place, confirm the previous save and mappings still work, launch through RecompLauncher, make normal save progress, exit through Citra, confirm the return to the library, then verify the launcher's backup/restore flow while the game is closed.

## Source and licenses

The release source archive includes the modified Android frontend, unchanged native libraries and HD inputs, tests, build script and corresponding original Citra unified source. It contains no ROM or private signing material.

- Citra: Nightly 2104 / commit `0ff3440`, GPL-2.0-or-later; existing notices retained.
- `RecompSaveDoor.java`: copied unchanged from [RecompLauncher](https://github.com/elripalda/RecompLauncher/blob/main/docs/android/RecompSaveDoor.java), version 1. The upstream GPL-3.0 license is included as `android/app/src/main/assets/licenses/RecompSaveDoor-GPL-3.0.txt` and in the APK.
- Release packaging/frontend work: edremix. Existing game artwork and trademarks retain their respective ownership.

Integration follows the upstream [Android guide](https://github.com/elripalda/RecompLauncher/blob/main/docs/ANDROID.md) and [save-door specification](https://github.com/elripalda/RecompLauncher/blob/main/docs/DEVELOPERS.md#save-door-cloud-saves-for-android-builds-that-keep-saves-private).
