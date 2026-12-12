# Dr. Mario Miracle Cure 3DS HD PC-Port by edremix

<a href="https://recomplauncher.com"><picture><source media="(prefers-color-scheme: dark)" srcset="https://recomplauncher.com/assets/press/launcher/badge-light.svg"><img alt="Get it on RecompLauncher" src="https://recomplauncher.com/assets/press/launcher/badge-dark.svg" height="48"></picture></a>

Citra-based standalone Windows and Android editions with 428 captured HD texture replacements.

**This repository and its releases contain no game ROM.** Supply a compatible, Citra-readable Dr. Mario: Miracle Cure dump with title ID `000400000013BB00`.

<a href="https://www.buymeacoffee.com/edremix" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" style="height: 60px !important;width: 217px !important;" ></a>

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/J3J51IXR7B)

## RecompLauncher / portable play

The new Windows portable build adds RecompLauncher Easy Setup: select your own `.3ds`, `.cci` or `.cxi` dump, adjust graphics settings and press Play. Extract the ROM-free `DrMario-HD-PC-Port-1.1.1-Windows-x64.zip` to a short writable folder and add it as a local build. The ZIP must be attached to a release before catalog installation can work; the older 1.1 setup EXE is not a launcher package.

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

Open [Releases](https://github.com/edremix/Dr-Mario-Miracle-Cure-3DS-HD-PC-Port-by-edremix/releases) for the ROM-free packages:

- **Windows 1.1:** `DrMario-HD-PC-Port-1.1-Setup-Without-ROM.exe`. Setup asks for a `.3ds`, `.cci` or `.cxi` file, checks its title ID, and copies it into the installation. Windows 10/11 x64 and .NET Framework 4.8 are required for setup. The installer is not Authenticode-signed.
- **Android 1.0.1:** `DrMario-HD-ohne-ROM-v1.0.1.apk`. Install the APK, choose your ROM once, then start the game. ARM64, Android 9 or newer. Built on Citra Nightly 2104, including the gamepad fixes tested by the user with a GameSir G8 Plus.
- Edition source archives and the English Windows setup guide are attached to the release.

## Windows installation and setup

1. Close Dr. Mario and its Citra window.
2. Run the ROM-free Windows installer.
3. Select your compatible ROM using **Browse**.
4. Choose a writable installation folder and click **Install**.
5. Use the desktop or Start menu shortcut to play. **Settings** opens the bundled Citra configuration; **About** shows the release title.

See the [English installation and setup guide](docs/Installation-and-Setup-Without-ROM-EN.pdf). The installer includes the same guide as PDF and HTML.

The established Windows save location is `<Documents>/Codex/DrMario-Daten`. Close the game before backing up this folder. In-place Windows updates keep configuration, while the uninstaller preserves external saves and generated user data.

## Android controls and setup

Pair a Bluetooth controller before starting the app. Use **Gamepad-Belegung** to map inputs in this app. Standard Android controller mappings are provided as fallback. **Gamepad testen** in the starter displays incoming Android keys and axes. Mappings in a separate Citra installation do not transfer to this app.

The Android edition uses a historical Citra core with 4 KB ELF segment alignment. A phone with a 16 KB Android kernel may need Android's compatibility mode. Windows and Android have separate saves; the two Android package IDs also store data independently.

## Source and build information

- `windows/`: English launcher and x64 Windows installer/uninstaller sources.
- `android/`: modified Citra Android frontend source. Native libraries and the HD asset ZIP are provided through the ROM-free Android source release archive rather than Git history.
- Release source archives include the corresponding Citra unified source. Read their build instructions and supply the referenced runtime/asset inputs before building.
- Private signing keys and game dumps are excluded. Android reproductions need a new signing key; it will not update an APK signed with the original release key.

## Attribution and validation

Release packaging and HD work: **edremix**. Powered by **Citra Nightly 2104 / commit 0ff3440**. Citra software is GPL-2.0-or-later; see [LICENSE-Citra.txt](LICENSE-Citra.txt) and the source archives. Game artwork and trademarks retain their respective ownership. This is an unofficial project.

Windows installation, ROM import, update preservation, uninstallation and all 428 replacement texture hashes were checked. The Android gamepad correction passed automated mapping checks and was confirmed working by the user. Full coverage of every game mode and animation is not independently established beyond the captured textures.
