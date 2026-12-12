# Changelog

## Windows portable 1.1.1

- Add a ROM-free Windows x64 ZIP and RecompLauncher Easy Setup, title-ID checking, graphics settings, save backups and folder buttons.
- Add opt-in `--game` arguments, a portable marker and fullscreen startup in Big Picture mode.
- Portable/RecompLauncher sessions keep settings, saves, logs and caches under the existing Citra `Emu/user` portable directory. The release ships HD textures there but never live settings, saves or caches. Updates preserve generated files.
- Existing installer users retain their established save location; no old saves are copied automatically. The new manifest lists only the portable paths. Back up existing saves before changing editions.
- Ship defaults separately, disable startup update checks in portable sessions, and omit the maintenance tool and installer from the ZIP.
- Normalize the optional existing ROM-free Android APK's release filename to include Android and arm64 without changing its bytes, package ID, version or signing key.
- No changes to the emulator core, gameplay, HD artwork or save/config formats.
