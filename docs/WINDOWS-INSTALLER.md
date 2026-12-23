# Windows installer 1.1.3 — installation and setup

**Dr. Mario Miracle Cure 3DS HD PC-Port by edremix**

Download `DrMario-HD-PC-Port-1.1.3-Setup-Without-ROM.exe` from the [shared Windows and Android release](https://github.com/edremix/Dr-Mario-Miracle-Cure-3DS-HD-PC-Port-by-edremix/releases/tag/v1.1.3).

## Requirements and installation

- Windows 10/11 x64, .NET Framework 4.8 and a graphics driver compatible with Citra.
- Your own Citra-readable Dr. Mario: Miracle Cure dump: `.3ds` or `.cci` (NCSD), or `.cxi` (NCCH), title ID `000400000013BB00`. CIA installation packages are not accepted. The installer does not decrypt or convert games.
- A short writable application folder and sufficient space for Citra, HD textures, the imported ROM and temporary extraction. No separate emulator installation is required.

1. Close Dr. Mario and its bundled Citra window.
2. Run the ROM-free installer under your Windows account. The default destination is `%LOCALAPPDATA%\Programs\DrMarioHD`.
3. Beside **Dr. Mario ROM**, click **Browse...** and select your compatible dump.
4. Choose the installation folder and click **Install**. Setup checks the container and title ID before installing and copies the selected ROM to `Game\DrMario.3ds`. Your source file is kept.
5. Start the game using the desktop shortcut or Start menu entry. The game opens in fullscreen by default. Launch `DrMario.exe --windowed` to use a normal window. The Start menu also contains **Settings**, **About**, and **Installation and Setup**.

The installer, launcher, uninstaller and Windows Installed apps entry report version **1.1.3**. The installer is not Authenticode-signed. No ROM, decryption keys or private signing material is distributed.

## Controls and HD settings

Open **Settings**, then **Emulation > Configure... > Controls**. Pair Bluetooth controllers before opening Citra and map the buttons in this bundled instance. A separate Citra installation has separate mappings. The mouse operates the emulated lower touchscreen.

All 428 HD texture replacements are included. Custom textures and asynchronous loading are enabled in the fresh-install configuration. Adjust internal resolution and the two-screen layout through Citra settings; reduce resolution if performance is low. The regular game launch uses Citra's fullscreen mode (`-f`); Citra displays it as a borderless fullscreen window. Choose **Side by side** for wide monitors, **Stacked** to keep the handheld screen order, or an upper-screen layout when the lower touch screen is not needed. The original Citra core, game behavior and HD artwork are unchanged by this launcher update.

## Update, saves and uninstall

For an existing **installer 1.1 or 1.1.2 installation**, close the game, back up your data, and install 1.1.3 into the same application folder. Select the compatible ROM again. Setup preserves existing configuration files and selects the English Citra interface.

- Save/NAND/SD-card data: `<Documents>\Codex\DrMario-Daten`. The established path is retained, including Windows-redirected Documents folders.
- Configuration, textures and local caches: `<installation>\Emu\user`. Back up `Emu\user\config` for settings.
- Uninstallation removes installer-owned files and the installed ROM copy, while preserving external saves, configuration and newly generated user files. The original ROM you selected is not removed.

**Keep this installer edition separate from the portable/RecompLauncher edition.** The current portable ZIP is also version 1.1.3, but uses its own `Emu\user` save paths and ROM selection. Do not install over a portable folder. Saves are not migrated automatically between editions. Use the [portable guide](https://github.com/edremix/Dr-Mario-Miracle-Cure-3DS-HD-PC-Port-by-edremix/blob/main/docs/RECOMPLAUNCHER.md) for RecompLauncher.

## Troubleshooting and sources

If the game does not start, check `Emu\citra-qt.exe` and `Game\DrMario.3ds`, then run setup again with a compatible dump. Use the main launcher shortcut so the established save routing is applied. Close all game windows before repairing or updating.

Installer payloads use SHA-256 integrity checking. Release checksums are in `SHA256SUMS-Windows-Installer-1.1.3.txt`. `Sources` contains launcher/installer sources, build instructions and the unchanged corresponding Citra unified source. The separate `DrMario-HD-PC-Port-1.1.3-Windows-Installer-source.zip` contains the same source inputs. Build with Python 3, Visual Studio C++ x64 Build Tools, a Windows SDK and the .NET Framework x64 C# compiler:

```powershell
python windows/build-installer.py --base-installer "D:\Inputs\DrMario-HD-PC-Port-1.1-Setup-Without-ROM.exe" --output "D:\Release"
```

The builder accepts only the pinned public ROM-free 1.1 installer, preserves its sanitized runtime/HD/default-configuration inputs, compiles the updated launcher and import-only installer/uninstaller, and creates the source archive. It never builds a bundled-ROM installer. Download the base from [release 1.1](https://github.com/edremix/Dr-Mario-Miracle-Cure-3DS-HD-PC-Port-by-edremix/releases/tag/v1.1).

Citra Nightly 2104 / commit `0ff3440` is GPL-2.0-or-later; its license is included. This is an unofficial Citra-based HD edition. Artwork and trademarks retain their respective ownership.
