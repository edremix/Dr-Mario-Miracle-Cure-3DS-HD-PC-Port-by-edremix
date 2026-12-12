# RecompLauncher integration report

This report records the Windows 1.1.1 integration. The later Android 1.1.2 save-door and menu work is documented in [the Android guide](ANDROID-RECOMPLAUNCHER.md); its test limits supersede the Android follow-up status below.

## What I added

- A format-1 root `recomplauncher.json`: named ROM input, verified title-ID check, direct start, internal resolution/layout/HD texture/window settings, exact portable save/config/log/mod paths, folder buttons, Windows requirement and actionable exit codes. There was no existing profile in the repository or 1.1 installer payload.
- An opt-in Windows adapter in the existing launcher: `--game`, portable marker, `RECOMPLAUNCHER=1`, Big Picture fullscreen, default-key merging, updater guards and child-process waiting. Without opt-in, the installed launch command and established save routing are unchanged. No gameplay, artwork, emulator core or save/config format changes.
- A reproducible ROM-free Windows ZIP packaging script. The profile is at the archive root beside `DrMario.exe`; defaults are separate from live settings. Runtime files are allowlisted; generated saves/config/caches, installer, updater and signing material are excluded. The optional existing signed Android APK is copied under an Android/arm64 filename, without changing its bytes.
- The theme-aware README badge. The current public catalog was checked by matching this repository and had no entry, so the badge links to the homepage rather than an invented game ID.

## What I checked, and how

- Read ADD-SUPPORT.md, the complete DEVELOPERS.md, the schema and ANDROID.md from the upstream repository on 2026-12-12. The project is public, unarchived, has no refusal of contributions and had no prior RecompLauncher PR in the repository search.
- JSON Schema Draft 7 validation with Python jsonschema: passed.
- Compiled the x64 launcher with MSVC `/W4 /WX /O2 /MT` and the Windows SDK.
- All 15 Windows adapter integration tests passed: NCCH/NCSD headers, wrong/missing/truncated inputs, existing settings and save preservation, repeated initialization, updater rejection, opt-in environment, unchanged installed startup without new arguments, Big Picture and explicit window flags, concurrent sessions and child exit propagation. Header fixtures contain no game content; process tests use a small fake runtime.
- Built and CRC-checked the portable ZIP with all 428 HD textures. Audited archive paths and source archive members for ROM/key/signing files. Compared the bundled native runtime and texture bytes with the existing inputs. No ROM was added to the package or repository.
- Real Windows startup from the extracted portable layout with a private local ROM reached the HD main menu, rendered at full speed, created `savedata.dat` under the profile's SDMC path and closed normally with adapter exit code 0. No gameplay session or exhaustive graphics regression was claimed. The user's ordinary game/save directories were not used for this portable session.
- Traced Citra's `FileUtil::SetUserPath` and Qt configuration code in corresponding source commit `0ff3440`. The real run confirmed the portable paths and the Qt INI field names. Startup/manual update checks and the maintenance action rely on `UpdaterPrivate::HasUpdater` and `GetMaintenanceTool`. The package omits the maintenance executable; the adapter rejects one if added and forces both actual `UI/Updater\check_for_update_on_start` and `UI/Updater\update_on_close` flags off. There is no adapter updater, repair/download path or preparation program. The old installer/uninstaller is not shipped in the portable ZIP.
- Android `apksigner verify` passed. The normalized APK SHA-256 exactly matches the existing ROM-free release. ARM64, versionCode 401, stable application ID, normal launcher activity and ACTION_OPEN_DOCUMENT were checked. No APK rebuild or re-signing took place.
- `check.ids` comes from this project's existing title-ID documentation and ROM validation, confirmed with the private test copy. No independently sourced exact dump size/CRC32 was verified, so `dumps` is deliberately omitted. No RetroAchievements claim is set.
- Not tested: RecompLauncher's Developer tab/Easy Setup end to end, its update/backup/cloud round trip, Android installation from RecompLauncher, phone controls in this integration, Linux/Proton/Steam Deck/macOS. Only the Windows adapter was rebuilt; Citra and Android native code were not rebuilt.
- The source change is prepared for review and the new artifacts are built locally. The portable ZIP must be attached to a public release before catalog users can install it. Existing v1.1 release assets have not been replaced.

## Things that would make this project better

- **One relocatable data root and caches under `{data}/cache` — medium:** Citra Qt 2104 has no whole-user-dir argument or RECOMPLAUNCHER_DATA hook. Current writes stay within allowed, generated `{install}/Emu/user` paths and those exact paths are in the profile. A native frontend/core patch and rebuild would permit a single movable data path and the preferred cache layout.
- **Native Linux and macOS builds — large:** portable native packages would avoid relying on untested Proton and broaden Steam Deck/Mac access. The current profile declares only the Windows program; no Linux build exists to list or trace under `usr/`.
- **Controller-only setup/settings/quit and controller-specific prompts — medium:** the game supports controllers and Android has the existing GameSir fix, but the Windows picker and Citra desktop settings/quit are not a complete couch interface. SDL3 input modernization is a larger native-core change; the bundled SDL input is retained.
- **Console-look first-start defaults — small product decision:** the established HD release defaults (10x rendering and side-by-side layout) are retained. The profile exposes original resolution/layout as choices rather than silently changing the HD edition's established look.
- **Additional packaged/encrypted 3DS inputs — medium:** direct-play NCCH/NCSD dumps are supported. CIA installation and player-supplied decryption keys need dedicated import/validation paths; they are not falsely advertised as direct-play support.
- **Android save door and TV presentation — medium:** private Android saves need the documented provider before cloud saves can be advertised. LEANBACK launcher/banner and a controller-complete first-run path would improve TV use. Future code releases must increase versionCode and retain the original signing key.
- **Recomp Achievements — large:** integrating the library and agreeing on a set would add achievements, Beaten/Mastered progress and leaderboards. It is not implemented or advertised. See https://github.com/elripalda/RecompAchievements.
- **Exact dump catalog verification — small research task:** verified No-Intro/project size and CRC32 values would distinguish exact revisions beyond the supported title-ID check. No values were invented.

## Anything I wasn't sure about

The project is an emulator-based HD edition rather than a native recompilation. RecompLauncher listing eligibility and approval are for its maintainers; the badge and profile do not claim approval. The repository was absent from the downloaded public catalog. RecompLauncher itself was not installed or used for the end-to-end UI test, so launcher settings editing and save round trips remain manual release checks. The real Citra run also logged missing replacements for a few surfaces; the existing 428-texture coverage statement remains limited to captured files, not all possible graphics.

## Make it yours on RecompLauncher

A free developer account at https://recomplauncher.com/dev (sign in with GitHub) lets you claim the project, edit its page and art, see stats and player reports, and receive the Verified developer badge once approved. If eligible, submit the repository at https://recomplauncher.com/submit?platform=pc and publish the portable ZIP. No account or listing was created on your behalf.
