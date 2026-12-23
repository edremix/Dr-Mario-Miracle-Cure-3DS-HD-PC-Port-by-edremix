# Changelog

## Shared Windows and Android 1.1.3 (versionCode 413)

- Start the Windows installer and portable editions in borderless fullscreen by default; keep `--windowed` available.
- Clarify which existing Citra layouts suit stacked, standard and ultrawide use in RecompLauncher and setup documentation.
- Audit the available Citra dump: all 399 captured mip0 texture files have replacements; mip1/mip2 are intentionally skipped by the texture pack.
- Keep the HD artwork and original 3D meshes unchanged. The texture audit found no uncovered active texture in the available dump.
- Increase Android versionName to 1.1.3 and versionCode to 413 with the existing package ID and release signing certificate.
- Publish ROM-free Windows portable, Windows installer and Android ARM64 packages on one release page with corresponding sources and SHA-256 checksums.

## Windows installer 1.1.2

- Add the ROM-free import installer to the shared `v1.1.2` release alongside Windows portable and Android.
- Update setup/uninstaller assembly versions, setup labels, Windows Installed apps DisplayVersion and installed launcher About text to 1.1.2.
- Retain the original installer product identity, default folder, external save routing, ROM import and in-place configuration preservation.
- Include updated English HTML/Markdown setup documentation, corresponding sources and an import-only reproducible build script.
- Keep the original Citra runtime, all 428 HD textures and clean default configuration unchanged. This installer uses the established installer paths, separate from the portable/RecompLauncher edition.


## Shared Windows and Android 1.1.2

- Publish the Windows x64 portable ZIP and Android ARM64 APK on one release page, tag `v1.1.2`.
- Rebuild the Windows launcher with file/product version 1.1.2.0 and set both packaging version defaults to 1.1.2.
- Keep Android 1.1.2 (versionCode 412) byte-identical to its signed Android-only release; no reinstall is needed for users already on 1.1.2.
- Keep the Citra runtimes, HD textures, gameplay and data formats unchanged. Supply shared download links, platform guides, corresponding sources and SHA-256 checksums.
- Older platform releases and the legacy 1.1 installer remain historical downloads. All public packages remain ROM-free.

## Android 1.1.2 (versionCode 412)

- Add the unchanged official RecompLauncher save door, restricted to this title's existing SDMC data folder and the signed launcher. No save migration or broad storage permission.
- Return to the RecompLauncher library after a launcher-started game stops.
- Add controller-focus navigation to the starter and Citra drawer; menu inputs no longer go into the game, and explicit in-game mappings stay in effect.
- Add Android TV launcher entry/banner, scrollable landscape-friendly starter, and English/German launcher strings.
- Keep the existing package ID, release key, all seven native libraries and all 428 HD textures. Updates preserve ROM import, saves and mappings. No ROM is distributed.
- Android/Windows cloud sets stay separate; no cross-platform synchronization is advertised. Device and real-cloud verification remain pending.

## Windows portable 1.1.1

- Add a ROM-free Windows x64 ZIP and RecompLauncher Easy Setup, title-ID checking, graphics settings, save backups and folder buttons.
- Add opt-in `--game` arguments, a portable marker and fullscreen startup in Big Picture mode.
- Portable/RecompLauncher sessions keep settings, saves, logs and caches under the existing Citra `Emu/user` portable directory. The release ships HD textures there but never live settings, saves or caches. Updates preserve generated files.
- Existing installer users retain their established save location; no old saves are copied automatically. The new manifest lists only the portable paths. Back up existing saves before changing editions.
- Ship defaults separately, disable startup update checks in portable sessions, and omit the maintenance tool and installer from the ZIP.
- Normalize the optional existing ROM-free Android APK's release filename to include Android and arm64 without changing its bytes, package ID, version or signing key.
- No changes to the emulator core, gameplay, HD artwork or save/config formats.
