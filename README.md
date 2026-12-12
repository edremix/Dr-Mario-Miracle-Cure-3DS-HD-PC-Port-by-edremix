# Dr. Mario Miracle Cure 3DS HD PC-Port by edremix

<a href="https://recomplauncher.com"><picture><source media="(prefers-color-scheme: dark)" srcset="https://recomplauncher.com/assets/press/launcher/badge-light.svg"><img alt="Get it on RecompLauncher" src="https://recomplauncher.com/assets/press/launcher/badge-dark.svg" height="48"></picture></a>

Citra-based standalone Windows and Android editions with 428 captured HD texture replacements.

**This repository and its releases contain no game ROM.** Supply a compatible, Citra-readable Dr. Mario: Miracle Cure dump with title ID `000400000013BB00`.

<a href="https://www.buymeacoffee.com/edremix" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" style="height: 60px !important;width: 217px !important;" ></a>

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/J3J51IXR7B)

## RecompLauncher / portable play

The new Windows portable build adds RecompLauncher Easy Setup: select your own `.3ds`, `.cci` or `.cxi` dump, adjust graphics settings and press Play. Extract the ROM-free `DrMario-HD-PC-Port-1.1.2-Windows-x64.zip` to a short writable folder and add it as a local build. The portable ZIP is available alongside Android in the shared release 1.1.2; catalog installation also needs RecompLauncher listing approval. The Windows 1.1.2 setup EXE is also available on that release page for conventional installation. Use the portable ZIP for RecompLauncher.

Read the [portable setup and build guide](docs/RECOMPLAUNCHER.md). Portable settings, saves and logs are generated under `Emu/user` and are excluded from the ZIP; existing installer saves are not copied automatically. This remains a Citra-based edition. Linux/Proton, Steam Deck and macOS support are untested.

## HD improvements

- Reworked capsule and virus artwork, rounded capsule ends and detached pieces, and additional animation/state variants.
- Cleaner menus, playfield frames, HUD labels, numbers, controller prompts, special pieces and light effects.
- Corrected clipping and transparency boundaries while preserving the original texture coordinates.
- Original-faithful upscaling for remaining portraits, logos, font atlases and model/material textures; original 3D meshes retained.
- Configurable high-resolution rendering, asynchronous texture loading and a mobile-sized texture pack.
- English Windows release packaging, ROM import, save-path stability work and Android gamepad fixes.

Read the [complete HD improvement overview](docs/HD-IMPROVEMENTS.md).

## Screenshots

![HD gameplay - original upper 3DS screen](docs/screenshots/gameplay-top-screen-2400x1440.png)

The image above is a lossless crop of the upper 3DS screen. The [screenshot gallery](docs/SCREENSHOTS.md) also includes original **5120 x 1440 (32:9) super-ultrawide** gameplay and menu captures, plus a close-up of the HD sprites. Ultrawide examples show Citra's two-screen layout with original screen proportions, not an extended game camera.

## Downloads

Open the [shared Windows and Android release 1.1.2](https://github.com/edremix/Dr-Mario-Miracle-Cure-3DS-HD-PC-Port-by-edremix/releases/tag/v1.1.2) for the current ROM-free packages. Both editions use release version **1.1.2**; older releases remain available as history:

- **Windows portable 1.1.2:** `DrMario-HD-PC-Port-1.1.2-Windows-x64.zip`, with RecompLauncher support and direct ROM selection. See the [portable setup guide](docs/RECOMPLAUNCHER.md).
- **Windows installer 1.1.2:** `DrMario-HD-PC-Port-1.1.2-Setup-Without-ROM.exe`, on the same shared release page. Setup asks for a `.3ds`, `.cci` or `.cxi` file, checks its title ID, and copies it into the installation. Windows 10/11 x64 and .NET Framework 4.8 are required for setup. The installer is not Authenticode-signed. See the [installer setup/update guide](docs/WINDOWS-INSTALLER.md).
- **Android 1.1.2:** `DrMario-HD-1.1.2-Android-arm64.apk`. ROM-free update with RecompLauncher save-door integration, automatic return to its library, improved controller menu navigation and Android TV entry. ARM64, Android 9 or newer; same package/signing key as Android 1.0.1. See the [Android update and cloud-save guide](docs/ANDROID-RECOMPLAUNCHER.md).
- Android and Windows installer source archives, platform guides and SHA-256 checksums are attached to the shared release. Windows corresponding source is also included inside each Windows package.

## Windows installation and setup

1. Close Dr. Mario and its Citra window.
2. Run the ROM-free Windows installer.
3. Select your compatible ROM using **Browse**.
4. Choose a writable installation folder and click **Install**.
5. Use the desktop or Start menu shortcut to play. **Settings** opens the bundled Citra configuration; **About** shows the release title.

See the current [English installer installation and update guide](docs/WINDOWS-INSTALLER.md). Installer 1.1.2 includes it as HTML and Markdown. The [older PDF](docs/Installation-and-Setup-Without-ROM-EN.pdf) describes release 1.1.

The established Windows save location is `<Documents>/Codex/DrMario-Daten`. Close the game before backing up this folder. In-place Windows updates keep configuration, while the uninstaller preserves external saves and generated user data.

## Android controls and setup

Install the new APK over Android 1.0.1 or 1.1.2; do not uninstall first. Existing ROM import, local saves and mappings stay in place.

Pair a Bluetooth controller before starting the app. Use **Gamepad-Belegung** to map inputs in this app. Standard Android controller mappings are provided as fallback. **Gamepad testen** in the starter displays incoming Android keys and axes. Mappings in a separate Citra installation do not transfer to this app.

The Android edition uses a historical Citra core with 4 KB ELF segment alignment. A phone with a 16 KB Android kernel may need Android's compatibility mode. Windows and Android have separate cloud-save sets; the two Android package IDs also store data independently. Android 1.1.2 exposes only this game's normal save folder to the officially signed RecompLauncher; no ROM, textures, emulator settings or keys are exposed. A real device/cloud round-trip test is still required.

## Source and build information

- `windows/`: English launcher and x64 Windows installer/uninstaller sources.
- `android/`: modified Citra Android frontend source. Native libraries and the HD asset ZIP are provided through the ROM-free Android source release archive rather than Git history.
- Release source archives include the corresponding Citra unified source. Read their build instructions and supply the referenced runtime/asset inputs before building.
- Private signing keys and game dumps are excluded. Android reproductions need a new signing key; it will not update an APK signed with the original release key.

## Attribution and validation

Release packaging and HD work: **edremix**. Powered by **Citra Nightly 2104 / commit 0ff3440**. The unchanged upstream RecompSaveDoor component is GPL-3.0 and its license is included in Android assets/licenses; see [Android attribution](docs/ANDROID-RECOMPLAUNCHER.md#source-and-licenses). Citra software is GPL-2.0-or-later; see [LICENSE-Citra.txt](LICENSE-Citra.txt) and the source archives. Game artwork and trademarks retain their respective ownership. This is an unofficial project.

Windows installation, ROM import, update preservation, uninstallation and all 428 replacement texture hashes were checked. The Android gamepad correction passed automated mapping checks and was confirmed working by the user. Full coverage of every game mode and animation is not independently established beyond the captured textures.
